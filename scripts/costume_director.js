// Costume Director v8: Hard costume lock, palette override & script-text guard
'use strict';

export const PRESET_PALETTES = {
  deadpool_merc: {
    primer: '#9e1b1b',
    sekunder: '#1f1f24',
    aksen: '#4a3525',
    maskStyle: 'full_face_fabric_expressive_eyes',
    weapon: 'katana_kembar'
  },
  jason_hockey: {
    primer: '#3c4237',
    sekunder: '#2b2d2a',
    aksen: '#d8d4c8',
    maskStyle: 'hockey_mask_full_face',
    weapon: 'parang_berkarat'
  },
  iron_guard: {
    primer: '#2b2e38',
    sekunder: '#5b626d',
    aksen: '#3aa0ff',
    maskStyle: 'full_face',
    weapon: 'sarung_tangan_besi'
  },
  green_ruler: {
    primer: '#1b6b3a',
    sekunder: '#c97a2b',
    aksen: '#1f8a52',
    maskStyle: 'full_face_steel_grille',
    weapon: 'zirah_berat'
  }
};

export function inferPaletteFromText(text = '') {
  const t = String(text || '').toLowerCase();
  if (t.includes('deadpool') || t.includes('merah-hitam') || t.includes('tentara bayaran merah')) {
    return PRESET_PALETTES.deadpool_merc;
  }
  if (t.includes('jason') || t.includes('hoki') || t.includes('parang')) {
    return PRESET_PALETTES.jason_hockey;
  }
  if (t.includes('zirah hijau') || t.includes('penguasa')) {
    return PRESET_PALETTES.green_ruler;
  }
  return null;
}

export function resolveCostumeLock(cfg, actorName, sceneDialogText = '') {
  const locks = (cfg && cfg.character_costume_lock) || {};
  const lock = locks[actorName] || {};
  const karList = (cfg && cfg.karakter) || [];
  const kar = karList.find(k => k && k.nama === actorName) || {};
  const ov = kar.kostum_override || {};
  const inferred = inferPaletteFromText(sceneDialogText) || {};

  const primer =
    ov.baju ||
    lock.warna_kostum_primer ||
    lock.baju ||
    inferred.primer ||
    '#2b2e38';

  const sekunder =
    ov.celana ||
    lock.warna_kostum_sekunder ||
    lock.sarung_tangan ||
    inferred.sekunder ||
    '#1f1f24';

  const aksen =
    ov.masker ||
    lock.visor_glow ||
    lock.aura ||
    inferred.aksen ||
    '#8fe0ff';

  return {
    actor: actorName,
    locked: Boolean(locks[actorName] || kar.kostum_override),
    maskStyle: lock.mask_style || inferred.maskStyle || 'full_face',
    primer,
    sekunder,
    aksen,
    sepatu: ov.sepatu || lock.sepatu || sekunder,
    source: locks[actorName] ? 'character_costume_lock' : (kar.kostum_override ? 'kostum_override' : 'fallback')
  };
}

export function validateSceneCostumes(cfg) {
  const warnings = [];
  const scenes = (cfg && cfg.adegan) || [];
  scenes.forEach((sc, idx) => {
    const dlgText = (sc.dialog || []).map(d => d.teks || '').join(' ');
    const actors = sc.aktor || [];
    actors.forEach(a => {
      const res = resolveCostumeLock(cfg, a.nama, dlgText);
      if (!res.locked) {
        warnings.push(`Scene ${idx}: aktor "${a.nama}" belum punya lock eksplisit`);
      }
      if (/merah-hitam/i.test(dlgText) && /biru|toska/i.test(res.primer)) {
        warnings.push(`Scene ${idx}: konflik warna merah-hitam vs ${res.primer} pada "${a.nama}"`);
      }
    });
  });
  return warnings;
}
