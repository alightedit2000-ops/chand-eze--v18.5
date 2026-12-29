// Story & Diorama Director v10 (Asal Mula / Shorts 3D Style)
'use strict';

export const STORY_STYLE_PRESET = {
  id: 'asal_mula_3d_diorama',
  aspectRatio: '9:16',
  fps: 60,
  pacing: 'narrator_led_visual_contrast',
  lighting: 'warm_daylight_soft_shadow',
  palette: {
    mangoLeaf: '#2f6f3e',
    mangoFruitRipe: '#f2b705',
    mangoFruitUnripe: '#589c3b',
    soilWarm: '#6b4f3a',
    wireRust: '#5c534a',
    antRed: '#b83227',
    krotoCream: '#f3ebd8'
  },
  shotTypes: [
    'establishing_diorama',
    'prop_closeup_contrast',
    'character_reaction_medium',
    'split_comparison_A_vs_B',
    'cutaway_inside_fruit',
    'overhead_network_bridge',
    'payoff_handover'
  ]
};

export function buildStoryBeat(beat) {
  return {
    id: beat.id || 'beat',
    startSec: beat.startSec || 0,
    durationSec: beat.durationSec || 4,
    shotType: beat.shotType || 'character_reaction_medium',
    narration: beat.narration || '',
    propsFocus: beat.propsFocus || [],
    factCallout: beat.factCallout || null,
    actors: (beat.actors || []).map(a => ({
      name: a.name,
      state: a.state || 'active',
      expression: a.expression || 'netral',
      speaking: Boolean(a.speaking),
      lipSync: Boolean(a.lipSync),
      action: a.action || 'idle_observe'
    }))
  };
}
