// World & PBR Texture Director v14: Sharp procedural textures + infinite horizon/fog dome
'use strict';

export const WORLD_TEXTURE_CONFIG = {
  textureQuality: {
    mode: 'procedural_pbr_sharp',
    anisotropy: 16,
    canvasResolutionPx: 1024,
    bumpStrength: 0.45,
    roughnessMapEnabled: true,
    disallowFlatSolidColor: true,
    patterns: {
      leafVShirt: { tileRepeat: [6, 6], weaveNoise: true, microStitch: true },
      soilGranular: { tileRepeat: [32, 32], pebbleScatter: true, moistureMask: true },
      grassClump: { tileRepeat: [40, 40], bladeVariation: true, tipHighlight: true },
      barkRidge: { tileRepeat: [8, 16], fissureDepth: 0.65, mossPatch: true },
      rustMetal: { tileRepeat: [10, 10], pitNoise: true, edgeWear: true }
    }
  },
  infiniteWorld: {
    disableArenaBox: true,
    groundPlane: {
      sizeM: 2400,
      segments: 128,
      followCameraSnapM: 12,
      uvWorldScale: 0.25
    },
    skyDome: {
      radiusM: 1600,
      zenithColor: '#5fa8e8',
      horizonColor: '#d9ecfa',
      sunDisc: true
    },
    fog: {
      type: 'exp2_or_linear_blend',
      color: '#cfe3f2',
      nearM: 35,
      farM: 420,
      matchHorizon: true
    },
    distantLayers: {
      treeRingCount: 4,
      hillRidges: true,
      villageRoofSilhouettes: true
    }
  }
};

export function buildWorldEnvSpec(sceneCfg = {}) {
  const w = WORLD_TEXTURE_CONFIG.infiniteWorld;
  return {
    arenaBounded: false,
    ground: { ...w.groundPlane, surfaceType: sceneCfg.lokasi || 'halaman_rumah_diorama' },
    sky: { ...w.skyDome, timeOfDay: sceneCfg.waktu || 'siang' },
    fog: { ...w.fog },
    textures: { ...WORLD_TEXTURE_CONFIG.textureQuality }
  };
}
