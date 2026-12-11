#!/usr/bin/env python3
"""Zip the rule packs (stored, no compression) for a plugin's assets folder.

    python3 scripts/pack_zip.py ../aether_software/plugins/hrms/hr_payroll/assets/rule_packs.zip

Only packs with both a `.sfl` and a `.json` next to each other are included; stubs are skipped and listed.
The CSV files a pack declares in `reference_tables` go in beside it.
Demonstration packs under `example/` are left out. `sources/MANIFEST.json` goes in too, so a consumer can
show where each saved document was read (the documents themselves stay here).
"""
import json, pathlib, sys, zipfile

root = pathlib.Path(__file__).resolve().parent.parent / "countries"
out = pathlib.Path(sys.argv[1])
out.parent.mkdir(parents=True, exist_ok=True)
count = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as z:
    for sfl in sorted(root.rglob("*.sfl")):
        if sfl.relative_to(root).parts[0] == "example":
            continue  # illustrative figures, never shipped to a payroll
        meta = sfl.with_suffix(".json")
        if not meta.exists() or sfl.stat().st_size == 0:
            print("skipped (incomplete):", sfl.relative_to(root))
            continue
        tables = [meta.parent / t["file"] for t in json.loads(meta.read_text()).get("reference_tables", {}).values()]
        for f in (sfl, meta, *tables):
            z.write(f, f.relative_to(root).as_posix())
        count += 1
    z.write(root.parent / "sources" / "MANIFEST.json", "sources/MANIFEST.json")
print(f"{count} packs -> {out}")
