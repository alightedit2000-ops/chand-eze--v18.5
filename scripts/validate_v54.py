#!/usr/bin/env python3
"""Read-only structural validation for the v5.4 episode source."""
import json,sys
REQ=('schema_version','fps','audio_mode','render_pipeline_lock','sync_enforcement','material_and_physics_library','advanced_impact_environmental_physics','urutan_editor','master_prompt_directives','character_costume_lock','adegan')
def fail(s): print('FAIL:',s);raise SystemExit(2)
def main(p):
 d=json.load(open(p,encoding='utf8'))
 for k in REQ:
  if k not in d:fail('missing top-level key '+k)
 if not str(d['schema_version']).startswith('v5.4'):fail('not a v5.4 schema')
 if d['fps']!=60:fail('fps must remain 60')
 if d['audio_mode']!='external_ai_studio_sync':fail('external WAV sync mode changed')
 lock=d['render_pipeline_lock']
 if lock.get('mode')!='3d_pbr_hd_only' or lock.get('fallback_to_2d') is not False:fail('render pipeline lock mismatch')
 if d.get('subtitle_safe_bottom_px')!=240:fail('subtitle safe bottom must remain 240')
 if 'collision_policy' not in d['master_prompt_directives']['zero_clipping_and_physics']:fail('collision_policy missing')
 rows=0;codes=[];last_by_part={}
 for si,sc in enumerate(d['adegan']):
  if not isinstance(sc.get('dialog'),list):fail(f'adegan[{si}].dialog must be an array')
  for di,r in enumerate(sc['dialog']):
   rows+=1;codes.append(r.get('kode'))
   for k in ('mulai_sec','selesai_sec','durasi_est_sec','teks','speaker','mode'):
    if k not in r:fail(f"{sc.get('id')} row {di}: {k} missing")
   if r['selesai_sec']<=r['mulai_sec']:fail(f"{r.get('kode')}: invalid dialogue time range")
   if abs((r['selesai_sec']-r['mulai_sec'])-r['durasi_est_sec'])>.08:fail(f"{r.get('kode')}: duration mismatch")
   if r.get('mode') in ('vo_narasi','vo_batin','vo_closing') and (r.get('bicara') is not False or r.get('lip_sync') is not False or r.get('viseme_seq')!=[]):fail(f"{r.get('kode')}: VO must not lip-sync")
 print(f"OK: schema={d['schema_version']} scenes={len(d['adegan'])} dialogue_rows={rows} characters={len(d['character_costume_lock'])} fps={d['fps']}")
 print('Read-only check: source JSON is not rewritten by v18.')
if __name__=='__main__':
 if len(sys.argv)!=2:print('Usage: python3 scripts/validate_v54.py episode.json');raise SystemExit(1)
 main(sys.argv[1])
