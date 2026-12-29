#!/usr/bin/env python3
import json
import sys

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/validate_script.py cerita.json")
        sys.exit(1)

    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            cfg = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: Gagal membaca JSON: {exc}")
        sys.exit(1)

    if not isinstance(cfg, dict):
        print("ERROR: Data utama JSON harus berupa object.")
        sys.exit(1)

    locks = cfg.get("character_costume_lock", {})
    characters = cfg.get("karakter", {})
    scenes = cfg.get("adegan", [])

    if not isinstance(locks, dict):
        print("ERROR: 'character_costume_lock' harus berupa object.")
        sys.exit(1)
    if not isinstance(characters, (dict, list)):
        print("ERROR: 'karakter' harus berupa object atau array.")
        sys.exit(1)
    if not isinstance(scenes, list):
        print("ERROR: 'adegan' harus berupa array.")
        sys.exit(1)

    if isinstance(characters, dict):
        kar = {
            name: value for name, value in characters.items()
            if isinstance(value, dict)
        }
    else:
        kar = {
            item.get("nama"): item for item in characters
            if isinstance(item, dict) and item.get("nama")
        }

    issues = []

    for name, character in kar.items():
        if name not in locks and not character.get("kostum_override"):
            issues.append(
                f"Karakter '{name}' tidak punya character_costume_lock "
                "maupun kostum_override."
            )

    for i, scene in enumerate(scenes):
        if not isinstance(scene, dict):
            issues.append(f"Adegan {i}: format adegan harus berupa object.")
            continue

        dialogs = scene.get("dialog", [])
        actors = scene.get("aktor", [])
        if not isinstance(dialogs, list) or not isinstance(actors, list):
            issues.append(f"Adegan {i}: 'dialog' dan 'aktor' harus berupa array.")
            continue

        dlg_names = [
            d.get("nama", "") for d in dialogs if isinstance(d, dict)
        ]
        dlg_text = " ".join(
            d.get("teks", "") for d in dialogs
            if isinstance(d, dict) and isinstance(d.get("teks", ""), str)
        )

        if any(isinstance(n, str) and n.lower() == "narator" for n in dlg_names):
            for actor in actors:
                if not isinstance(actor, dict):
                    continue
                if actor.get("bicara") or actor.get("lip_sync"):
                    issues.append(
                        f"Adegan {i}: narasi Narator tapi aktor "
                        f"'{actor.get('nama')}' masih bicara/lip_sync=true."
                    )

        if "merah-hitam" in dlg_text.lower():
            for actor in actors:
                if not isinstance(actor, dict):
                    continue
                name = actor.get("nama")
                lock = locks.get(name, {})
                override = kar.get(name, {}).get("kostum_override", {})
                if not isinstance(lock, dict):
                    lock = {}
                if not isinstance(override, dict):
                    override = {}
                primary = str(
                    override.get("baju")
                    or lock.get("warna_kostum_primer")
                    or lock.get("baju")
                    or ""
                ).lower()

                if (
                    name == "tentara_merah"
                    and primary
                    and not primary.startswith("#")
                    and "red" not in primary
                    and "merah" not in primary
                ):
                    issues.append(
                        f"Adegan {i}: tentara_merah warna primer "
                        f"'{primary}' tidak cocok dengan merah-hitam."
                    )

    if issues:
        print("ISSUES FOUND:")
        for issue in issues:
            print(" -", issue)
        sys.exit(2)

    print("OK: JSON lolos validasi kostum & sinkronisasi naskah.")

if __name__ == "__main__":
    main()
