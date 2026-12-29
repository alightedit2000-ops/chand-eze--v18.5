#!/usr/bin/env python3
"""Compatibility wrapper for Chand Eze v18. Usage: python3 build.py episode.json voice.wav out.mp4 [audio_offset_sec]"""
import pathlib, subprocess, sys, shutil
H=pathlib.Path(__file__).resolve().parent
if len(sys.argv)<4:
    print('Usage: python3 build.py episode_v5_4.json voice.wav output.mp4 [audio_offset_sec]'); raise SystemExit(2)
blender=shutil.which('blender')
if not blender:
    print('ERROR: Blender 3.6+ is required for the v18 cinematic renderer.'); raise SystemExit(127)
args=[str(H/'scripts'/'blender_renderer_v18.py'),'--','--json',sys.argv[1],'--audio',sys.argv[2],'--out',sys.argv[3],'--resolution','1080x1920','--fps','60','--audio-offset',sys.argv[4] if len(sys.argv)>4 else '125']
raise SystemExit(subprocess.call([blender,'-b','--python']+args))
