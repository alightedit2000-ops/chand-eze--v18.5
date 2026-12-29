// Motion Smooth Director v12: ease-out 0.4s, overshoot, staggered entrance & crowd density
'use strict';

export const SMOOTH_MOTION_CONFIG = {
  easing: 'cubic-bezier(0.16, 1, 0.3, 1)',
  durationSec: 0.4,
  overshoot: {
    enabled: true,
    scalePeak: 1.08,
    positionOvershootRatio: 0.06,
    settleDurationSec: 0.14
  },
  antiStiff: {
    secondaryFollowLagSec: 0.06,
    headTiltDeg: 3.5,
    idleBreathAmp: 0.015
  },
  stagger: {
    mode: 'sequential',
    delaySec: 0.1
  },
  crowd: {
    enabled: true,
    minCount: 4,
    maxCount: 12,
    spreadRadiusM: 2.6,
    staggerSec: 0.1
  }
};

export function computeStaggeredEntrances(actors = [], baseStartSec = 0, stepSec = 0.1) {
  return actors.map((actor, idx) => ({
    name: actor.nama || actor.name || `actor_${idx}`,
    enterAtSec: Number((baseStartSec + idx * stepSec).toFixed(3)),
    durationSec: SMOOTH_MOTION_CONFIG.durationSec,
    easing: SMOOTH_MOTION_CONFIG.easing,
    overshoot: SMOOTH_MOTION_CONFIG.overshoot
  }));
}
