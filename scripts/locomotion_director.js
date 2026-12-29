// Locomotion Director v7: Real walk/run gait, stride phase, counter-swing & downed lock
'use strict';

export function computeLocomotion(actor, tSec, speedMps = 0) {
  const state = (actor && actor.state) || 'active';
  if (state === 'downed' || state === 'knocked_out' || state === 'fallen') {
    return {
      mode: 'downed',
      stridePhase: 0,
      hipBounce: 0,
      leftLegSwing: 0,
      rightLegSwing: 0,
      leftFootLift: 0,
      rightFootLift: 0,
      leftArmSwing: 0,
      rightArmSwing: 0,
      torsoBob: 0,
      runFactor: 0
    };
  }

  if (state === 'hold' || state === 'freeze' || state === 'static' || speedMps <= 0.05) {
    return {
      mode: 'idle',
      stridePhase: 0,
      hipBounce: 0,
      leftLegSwing: 0,
      rightLegSwing: 0,
      leftFootLift: 0,
      rightFootLift: 0,
      leftArmSwing: 0,
      rightArmSwing: 0,
      torsoBob: 0,
      runFactor: 0
    };
  }

  const isRun = speedMps >= 3.2 || state === 'run' || state === 'sprint';
  const freq = isRun ? 13.5 : 8.0;
  const phase = tSec * freq;
  const runFactor = isRun ? Math.min(1.0, speedMps / 6.0) : 0.45;
  const legAmp = isRun ? 0.72 : 0.42;
  const liftAmp = isRun ? 0.36 : 0.16;

  return {
    mode: isRun ? 'run' : 'walk',
    stridePhase: phase,
    hipBounce: Math.abs(Math.sin(phase)) * (isRun ? 0.12 : 0.05),
    leftLegSwing: Math.sin(phase) * legAmp,
    rightLegSwing: Math.sin(phase + Math.PI) * legAmp,
    leftFootLift: Math.max(0, Math.cos(phase)) * liftAmp,
    rightFootLift: Math.max(0, Math.cos(phase + Math.PI)) * liftAmp,
    leftArmSwing: Math.sin(phase + Math.PI) * legAmp * 0.75,
    rightArmSwing: Math.sin(phase) * legAmp * 0.75,
    torsoBob: -Math.abs(Math.sin(phase)) * (isRun ? 0.08 : 0.03),
    runFactor
  };
}
