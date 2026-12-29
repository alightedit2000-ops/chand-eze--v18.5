#!/usr/bin/env python3
"""Structural validator for Chand Eze Engine v5 external-sync JSON."""
import json, sys

REQUIRED_TOP = ("fps", "audio_mode", "subtitle_safe_bottom_px", "adegan")
DIALOG_FIELDS = ("durasi_est_sec", "mulai_sec", "selesai_sec", "viseme_seq")
NARRATION_TYPES = {"vo_narasi", "vo_batin", "vo_closing"}

def fail(msg):
    print("ERROR:", msg)
    raise SystemExit(2)

def main(path):
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    except Exception as e:
        fail(f"JSON tidak valid: {e}")
    for k in REQUIRED_TOP:
        if k not in d: fail(f"Key wajib hilang: {k}")
    if d["fps"] != 60: fail("fps harus 60")
    if d["audio_mode"] != "external_ai_studio_sync":
        fail('audio_mode harus "external_ai_studio_sync"')
    if d["subtitle_safe_bottom_px"] != 240:
        fail("subtitle_safe_bottom_px harus 240")
    if not isinstance(d["adegan"], list): fail("adegan harus array")
    count = 0
    for si, sc in enumerate(d["adegan"]):
        if not isinstance(sc, dict): fail(f"adegan[{si}] harus object")
        for di, row in enumerate(sc.get("dialog", [])):
            p = f"adegan[{si}].dialog[{di}]"
            for k in DIALOG_FIELDS:
                if k not in row: fail(f"{p}: key {k} hilang")
            a, b, dur = row["mulai_sec"], row["selesai_sec"], row["durasi_est_sec"]
            if not all(isinstance(x, (int, float)) for x in (a,b,dur)):
                fail(f"{p}: timestamp/durasi harus numerik")
            if a < 0 or b <= a or dur <= 0: fail(f"{p}: rentang waktu tidak valid")
            if abs((b-a)-dur) > 0.08: fail(f"{p}: durasi tidak cocok dengan selesai-mulai")
            if not isinstance(row["viseme_seq"], list): fail(f"{p}: viseme_seq harus array")
            prev = -1
            for vi, v in enumerate(row["viseme_seq"]):
                if v.get("v") not in {"A","I","U","E","O"}:
                    fail(f"{p}.viseme_seq[{vi}]: viseme harus A/I/U/E/O")
                off = v.get("offset_sec")
                if not isinstance(off, (int,float)) or off < 0 or off > dur:
                    fail(f"{p}.viseme_seq[{vi}]: offset di luar durasi")
                if off < prev: fail(f"{p}: viseme_seq harus urut")
                prev = off
            typ = str(row.get("type", row.get("jenis", ""))).lower()
            if typ in NARRATION_TYPES:
                if row.get("bicara") is not False or row.get("lip_sync") is not False or row["viseme_seq"]:
                    fail(f"{p}: narasi/batin/closing harus bicara=false, lip_sync=false, viseme_seq=[]")
            count += 1
    for key in ("collision_policy","ground_lock","foot_lock","fade_out"):
        if key not in d: print(f"WARNING: key engine v5 {key} tidak ditemukan")
    print(f"OK: JSON valid secara struktural; {len(d['adegan'])} adegan, {count} baris dialog.")
    print("Catatan: validasi ini tidak membuktikan waveform sync atau dukungan runtime untuk semua key.")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 scripts/validate_v5_json.py input.json"); raise SystemExit(1)
    main(sys.argv[1])
