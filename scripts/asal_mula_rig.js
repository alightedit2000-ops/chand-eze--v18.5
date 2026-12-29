// Asal Mula 3D Rig & Texture Spec v12 (Round White Head + Stick Limbs + Leaf Shirt)
'use strict';

export const ASAL_MULA_CHARACTERS = {
  dimas: {
    id: 'dimas',
    label: 'Dimas',
    rigStyle: 'round_white_head_stick_limbs',
    head: { shape: 'sphere_large', color: '#f5f5f2', hair: { style: 'glossy_side_swept_bangs', color: '#141518' } },
    torso: { shape: 'capsule_short', shirtColor: '#1b5e20', pattern: 'repeating_leaf_v_motif', beltColor: '#161817' },
    limbs: { style: 'thin_stick', color: '#121314', footLock: true },
    defaultExpression: 'netral',
    props: ['kepala_ikan', 'tali_penyeberang', 'keranjang_mangga', 'kroto']
  },
  juragan_sarmin: {
    id: 'juragan_sarmin',
    label: 'Juragan Sarmin',
    rigStyle: 'round_white_head_stick_limbs',
    head: { shape: 'sphere_large', color: '#f5f5f2', hair: { style: 'village_cap_or_dark', color: '#2b241d' } },
    torso: { shape: 'capsule_short', shirtColor: '#4a3728', pattern: 'village_stripe_or_leaf', beltColor: '#1c1a18' },
    limbs: { style: 'thin_stick', color: '#121314', footLock: true },
    defaultExpression: 'kesal',
    props: ['tangga_semprot', 'obor', 'kawat_berduri', 'kaleng_bekas']
  },
  tetangga: {
    id: 'tetangga',
    label: 'Tetangga',
    rigStyle: 'round_white_head_stick_limbs',
    head: { shape: 'sphere_large', color: '#f5f5f2', hair: { style: 'short_crop', color: '#242629' } },
    torso: { shape: 'capsule_short', shirtColor: '#4a5568', pattern: 'muted_casual', beltColor: '#1c1e22' },
    limbs: { style: 'thin_stick', color: '#121314', footLock: true },
    defaultExpression: 'kesal',
    props: ['tutup_hidung']
  }
};

export function getAsalMulaCharacter(name) {
  const key = String(name || '').toLowerCase();
  return ASAL_MULA_CHARACTERS[key] || ASAL_MULA_CHARACTERS.dimas;
}
