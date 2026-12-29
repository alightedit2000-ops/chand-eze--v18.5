// Auto-Bootstrap Patch v15 (Asal Mula 60fps + Smooth Motion + Sharp PBR + Unlimited World)
// Loaded automatically by style3d.html — no manual command needed.
(function() {
  'use strict';
  if (window.__ASAL_MULA_V15_BOOTSTRAPPED__) return;
  window.__ASAL_MULA_V15_BOOTSTRAPPED__ = true;

  window.ASAL_MULA_CONFIG = {
    version: 'v15',
    fps: 60,
    aspectRatio: '9:16',
    rigStyle: 'round_white_head_stick_limbs',
    motion: {
      easing: 'cubic-bezier(0.16, 1, 0.3, 1)',
      durationSec: 0.4,
      overshootScalePeak: 1.08,
      overshootPosRatio: 0.06,
      followLagSec: 0.06,
      staggerSec: 0.1,
      antiStiff: true
    },
    world: {
      unlimited: true,
      disableArenaWalls: true,
      groundSizeM: 2400,
      skyDomeRadiusM: 1600,
      fogNearM: 35,
      fogFarM: 420,
      horizonColor: '#d9ecfa',
      zenithColor: '#5fa8e8'
    },
    textures: {
      mode: 'procedural_pbr_sharp',
      anisotropy: 16,
      bumpStrength: 0.45,
      roughnessMap: true,
      disallowFlatSolidColor: true
    }
  };

  function makeProceduralCanvasTexture(type, size) {
    size = size || 512;
    const c = document.createElement('canvas');
    c.width = size;
    c.height = size;
    const ctx = c.getContext('2d');
    if (type === 'leaf_v_shirt') {
      ctx.fillStyle = '#1b5e20';
      ctx.fillRect(0, 0, size, size);
      // Fabric weave noise
      for (let i = 0; i < 6000; i++) {
        const x = Math.random() * size;
        const y = Math.random() * size;
        ctx.fillStyle = Math.random() > 0.5 ? 'rgba(255,255,255,0.035)' : 'rgba(0,0,0,0.05)';
        ctx.fillRect(x, y, 2, 2);
      }
      // Repeating V / leaf motif
      ctx.strokeStyle = '#66bb6a';
      ctx.lineWidth = Math.max(2, size / 96);
      const step = size / 6;
      for (let r = 0; r < 6; r++) {
        for (let col = 0; col < 6; col++) {
          const cx = col * step + step * 0.5;
          const cy = r * step + step * 0.5;
          ctx.beginPath();
          ctx.moveTo(cx - step * 0.22, cy - step * 0.14);
          ctx.lineTo(cx, cy + step * 0.18);
          ctx.lineTo(cx + step * 0.22, cy - step * 0.14);
          ctx.stroke();
        }
      }
    } else if (type === 'grass_ground') {
      ctx.fillStyle = '#3f6a2d';
      ctx.fillRect(0, 0, size, size);
      for (let i = 0; i < 9000; i++) {
        const x = Math.random() * size;
        const y = Math.random() * size;
        const g = Math.floor(90 + Math.random() * 80);
        const r = Math.floor(45 + Math.random() * 40);
        ctx.fillStyle = 'rgba(' + r + ',' + g + ',32,0.55)';
        ctx.fillRect(x, y, 2, 6);
      }
    } else if (type === 'soil_granular') {
      ctx.fillStyle = '#5c4332';
      ctx.fillRect(0, 0, size, size);
      for (let i = 0; i < 8000; i++) {
        const x = Math.random() * size;
        const y = Math.random() * size;
        const s = 1 + Math.random() * 3;
        ctx.fillStyle = Math.random() > 0.5 ? 'rgba(30,20,12,0.35)' : 'rgba(130,100,72,0.28)';
        ctx.fillRect(x, y, s, s);
      }
    }
    return c;
  }

  window.ASAL_MULA_PROCEDURAL_TEXTURES = {
    leafVShirt: makeProceduralCanvasTexture('leaf_v_shirt', 512),
    grassGround: makeProceduralCanvasTexture('grass_ground', 512),
    soilGranular: makeProceduralCanvasTexture('soil_granular', 512)
  };

  // Expose helper so any scene script can apply unlimited horizon + fog immediately
  window.applyAsalMulaWorldDefaults = function(scene, renderer, THREE) {
    if (!scene || !THREE) return;
    if (!scene.fog) {
      scene.fog = new THREE.Fog('#cfe3f2', 35, 420);
    }
    if (renderer && typeof renderer.setPixelRatio === 'function') {
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    }
    scene.userData = scene.userData || {};
    scene.userData.asalMulaV15 = true;
    scene.userData.arenaBounded = false;
  };
})();
