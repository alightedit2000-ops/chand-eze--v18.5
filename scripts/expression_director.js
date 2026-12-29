// Expression & Lip-Sync Director v5
// Mengatur ekspresi wajah sesuai emosi cerita + gerak mulut (lip-sync) saat karakter berbicara.
'use strict';

export const EXPRESSIONS = {
  netral:          { alis: 'flat',      mata: 'normal',   mulut: 'netral',       air_mata: false, keringat: false, pupil_scale: 1.0 },
  senang:          { alis: 'lift',      mata: 'normal',   mulut: 'senyum',       air_mata: false, keringat: false, pupil_scale: 1.05 },
  tertawa:         { alis: 'lift',      mata: 'tutup_bahagia', mulut: 'tawa_lebar', air_mata: false, keringat: false, pupil_scale: 1.0 },
  terbahak:        { alis: 'lift_high', mata: 'tutup_rapat',   mulut: 'tawa_nganga', air_mata: true,  keringat: false, pupil_scale: 1.0 },
  sedih:           { alis: 'turun_luar', mata: 'sayu',    mulut: 'cemberut',     air_mata: false, keringat: false, pupil_scale: 0.9 },
  nangis:          { alis: 'turun_dalam', mata: 'berkaca', mulut: 'mewek_getar', air_mata: true,  keringat: false, pupil_scale: 0.95 },
  marah:           { alis: 'tukik_tajam', mata: 'menyipit', mulut: 'geram',      air_mata: false, keringat: false, pupil_scale: 0.8 },
  kesal:           { alis: 'tukik_ringan', mata: 'setengah', mulut: 'miring_bawah', air_mata: false, keringat: true,  pupil_scale: 0.85 },
  intimidasi:      { alis: 'tukik_dalam', mata: 'tajam_dingin', mulut: 'seringai_tipis', air_mata: false, keringat: false, pupil_scale: 0.65 },
  merenung:        { alis: 'turun_tipis', mata: 'lihat_samping', mulut: 'datar_kecil', air_mata: false, keringat: false, pupil_scale: 0.9 },
  bengong:         { alis: 'naik_tipis',  mata: 'bundar_diam',   mulut: 'terbuka_o',   air_mata: false, keringat: false, pupil_scale: 0.8 },
  tatapan_kosong:  { alis: 'datar_lemas', mata: 'kosong_redup',  mulut: 'datar_tipis', air_mata: false, keringat: false, pupil_scale: 0.55 },
  hampa:           { alis: 'datar_lemas', mata: 'kosong_bayang', mulut: 'datar_lemas', air_mata: false, keringat: false, pupil_scale: 0.5 },
  kaget:           { alis: 'naik_tinggi', mata: 'belalak', mulut: 'nganga_o',    air_mata: false, keringat: true,  pupil_scale: 0.65 },
  cemas:           { alis: 'turun_luar',  mata: 'gelisah', mulut: 'bergelombang', air_mata: false, keringat: true,  pupil_scale: 0.75 }
};

export function resolveExpression(nama = 'netral') {
  const key = String(nama || 'netral').toLowerCase().replace(/\s+/g, '_');
  return EXPRESSIONS[key] || EXPRESSIONS.netral;
}

// Lip-sync sederhana berbasis waktu & suku kata/karakter teks saat karakter sedang bicara
export function computeLipSync(isSpeaking, tSec, text = '', speedHz = 6.5) {
  if (!isSpeaking) return { open: 0, width: 1.0, shape: 'closed' };
  const wave = Math.sin(tSec * Math.PI * 2 * speedHz);
  const mod = Math.sin(tSec * 2.7 + (text.length % 7)) * 0.35 + 0.65;
  const open = Math.max(0.08, Math.min(1.0, (wave * 0.5 + 0.5) * mod));
  const shapes = ['a', 'i', 'u', 'e', 'o'];
  const shape = open < 0.2 ? 'closed' : shapes[Math.floor(tSec * speedHz) % shapes.length];
  const width = shape === 'o' || shape === 'u' ? 0.65 : shape === 'i' || shape === 'e' ? 1.2 : 1.0;
  return { open: Number(open.toFixed(3)), width, shape };
}
