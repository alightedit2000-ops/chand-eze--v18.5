#!/usr/bin/env python3
"""Create a voice-activity map from a WAV for manual clip-to-dialogue alignment.
This detects energy/silence only; it does NOT identify words or speakers.
"""
import argparse,json, numpy as np, soundfile as sf
p=argparse.ArgumentParser();p.add_argument('wav');p.add_argument('--out',default='audio_activity_v18.json');p.add_argument('--threshold',type=float,default=.008);p.add_argument('--window',type=float,default=.08);p.add_argument('--min-gap',type=float,default=.24);p.add_argument('--min-duration',type=float,default=.22);a=p.parse_args()
x,sr=sf.read(a.wav,dtype='float32');
if x.ndim>1:x=x.mean(axis=1)
win=max(1,int(sr*a.window));n=len(x)//win
rms=np.array([np.sqrt(np.mean(x[i*win:(i+1)*win]**2)) for i in range(n)])
mask=rms>=a.threshold
# bridge brief pauses to create phrase candidates
maxgap=max(1,int(a.min_gap/a.window));i=0
while i<len(mask):
 if mask[i]:i+=1;continue
 j=i
 while j<len(mask) and not mask[j]:j+=1
 if i>0 and j<len(mask) and j-i<=maxgap:mask[i:j]=True
 i=j
segs=[];i=0
while i<len(mask):
 if not mask[i]:i+=1;continue
 j=i
 while j<len(mask) and mask[j]:j+=1
 st=i*a.window;en=min(len(x)/sr,j*a.window)
 if en-st>=a.min_duration:segs.append({'wav_start_sec':round(st,3),'wav_end_sec':round(en,3),'duration_sec':round(en-st,3),'mean_rms':round(float(rms[i:j].mean()),5)})
 i=j
out={'source_wav':a.wav,'sample_rate':sr,'duration_sec':round(len(x)/sr,3),'detection':'energy_only_not_asr_not_speaker_id','segments':segs}
json.dump(out,open(a.out,'w',encoding='utf8'),ensure_ascii=False,indent=2);print(json.dumps({'duration_sec':out['duration_sec'],'segments':len(segs),'output':a.out},indent=2))
