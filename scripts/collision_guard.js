// Anti-clipping & full-face homage costume lock for Chand Eze 3D renderer
'use strict';

export const FULL_FACE_HOMAGE = {
  dr_doom_homage: {
    label: 'Penguasa Zirah Hijau (Full-Face Mask)',
    mask_style: 'full_face_steel_grille',
    colors: {
      mask: '#c9d1d9',
      hood_cloak: '#1b6b3a',
      armor_trim: '#d4af37',
      tunic: '#233229',
      gauntlets: '#8f9ba8'
    },
    silhouette: ['hooded_draped_cloak', 'metal_brow_plate', 'mouth_grille_slots', 'belt_buckles']
  },
  aldous_homage: {
    label: 'Penjaga Tangan Besi (Full-Face Mask)',
    mask_style: 'full_face_brawler_visor',
    colors: {
      mask: '#1a2639',
      visor_glow: '#38bdf8',
      armor: '#1e3a5f',
      trim: '#eab308',
      gauntlets: '#2b4c7e'
    },
    silhouette: ['full_face_helmet', 'glowing_eye_slits', 'oversized_gauntlets', 'shoulder_pauldrons']
  }
};

export function clampActorsAwayFromPillars(actors, pillars, minClearance = 0.85) {
  for (const actor of actors) {
    actor.y = 0; // ground_lock
    for (const p of pillars) {
      const dx = actor.x - p.x;
      const dz = actor.z - p.z;
      const radius = (p.radius || 0.75) + (actor.radius || 0.45) + minClearance;
      const dist = Math.hypot(dx, dz);
      if (dist < radius) {
        const nx = dist > 1e-4 ? dx / dist : 1;
        const nz = dist > 1e-4 ? dz / dist : 0;
        actor.x = p.x + nx * radius;
        actor.z = p.z + nz * radius;
      }
    }
  }
  // Character-to-character minimum separation
  for (let i = 0; i < actors.length; i++) {
    for (let j = i + 1; j < actors.length; j++) {
      const a = actors[i], b = actors[j];
      const dx = b.x - a.x;
      const dz = b.z - a.z;
      const minSep = (a.radius || 0.45) + (b.radius || 0.45) + 0.55;
      const dist = Math.hypot(dx, dz);
      if (dist < minSep) {
        const nx = dist > 1e-4 ? dx / dist : 1;
        const nz = dist > 1e-4 ? dz / dist : 0;
        const push = (minSep - dist) * 0.5;
        a.x -= nx * push; a.z -= nz * push;
        b.x += nx * push; b.z += nz * push;
      }
    }
  }
}

export function cleanVoTags(text = '') {
  return text.replace(/<(gasp|sigh|chuckle|laugh|groan|pant)>/gi, '').replace(/\s{2,}/g, ' ').trim();
}
