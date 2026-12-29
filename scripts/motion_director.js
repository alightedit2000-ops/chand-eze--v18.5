// Motion Director v6: Script-driven choreography, state-aware idle & lock support
'use strict';

export const DEFAULT_MOTION_POLICY = {
  allowStaticStanding: true,
  respectSceneHold: true,
  respectDownedState: true,
  breathingHz: 0.35,
  swayAmplitude: 0.025,
  anticipationSec: 0.14,
  groundLock: true
};

export const CAMERA_PRESETS = {
  orbit_hero: { minHoldSec: 2.6, orbitDegPerSec: 16, easing: 'easeInOutSine' },
  dolly_in_dramatic: { minHoldSec: 2.4, dollySpeed: 0.6, easing: 'easeOutCubic' },
  low_angle_track: { minHoldSec: 2.2, pitchDeg: 14, followDamping: 0.18 },
  whip_pan_focus: { transitionSec: 0.35, minHoldSec: 2.5, easing: 'easeOutQuart' },
  over_the_shoulder: { minHoldSec: 2.8, offsetSide: 0.9, easing: 'easeInOutQuad' },
  hold_lock: { minHoldSec: 2.0, orbitDegPerSec: 0, easing: 'linear' }
};

export function applyAgileIdle(actor, tSec, policy = DEFAULT_MOTION_POLICY) {
  const state = (actor && actor.state) || 'active';
  actor.pose = actor.pose || {};

  // Jika karakter sedang terjatuh/KO/pingsan, hentikan gerak kiri-kanan & napas liar
  if (state === 'downed' || state === 'knocked_out' || state === 'fallen') {
    actor.pose.shoulderLift = 0;
    actor.pose.torsoLeanZ = 0;
    actor.pose.torsoTwistY = 0;
    actor.pose.kneeFlex = 0;
    actor.pose.armSwingOffset = 0;
    actor.pose.lockPosition = true;
    return actor;
  }

  // Jika adegan/aktor meminta diam (hold/freeze/static), kunci posisi tanpa goyang kiri-kanan
  if (state === 'hold' || state === 'freeze' || state === 'static') {
    actor.pose.shoulderLift = 0.008;
    actor.pose.torsoLeanZ = 0;
    actor.pose.torsoTwistY = 0;
    actor.pose.kneeFlex = 0;
    actor.pose.armSwingOffset = 0;
    actor.pose.lockPosition = true;
    actor.y = 0;
    return actor;
  }

  // Mode aktif: napas halus saja, tanpa menggeser z kiri-kanan secara acak
  const phase = (actor.seed || 0) * 1.7 + tSec;
  const breath = Math.sin(phase * Math.PI * 2 * (policy.breathingHz || 0.35));
  actor.pose.shoulderLift = breath * 0.015;
  actor.pose.torsoLeanZ = 0;
  actor.pose.torsoTwistY = 0;
  actor.pose.kneeFlex = Math.max(0, -breath) * 0.015;
  actor.pose.armSwingOffset = 0;
  actor.pose.lockPosition = false;
  actor.y = 0;
  return actor;
}

export function buildMicroSfxCue(actionType, atSec, actorId = 'aktor') {
  const map = {
    idle_shift: { jenis: 'desir_kain', db: -24, durasi_sec: 0.35 },
    turn_pivot: { jenis: 'whoosh_kecil', db: -18, durasi_sec: 0.28 },
    sprint_dash: { jenis: 'whoosh_dash', db: -12, durasi_sec: 0.45 },
    leap_arc: { jenis: 'lompat_angin', db: -14, durasi_sec: 0.40 },
    land_crouch: { jenis: 'mendarat_berat', db: -10, durasi_sec: 0.38 },
    guard_brace: { jenis: 'denting_zirah', db: -16, durasi_sec: 0.30 },
    camera_whip_pan: { jenis: 'kamera_whoosh', db: -15, durasi_sec: 0.32 },
    camera_focus_lock: { jenis: 'fokus_shutter', db: -20, durasi_sec: 0.18 }
  };
  const preset = map[actionType] || map.idle_shift;
  return { at: Number(atSec.toFixed(2)), aktor: actorId, ...preset };
}
