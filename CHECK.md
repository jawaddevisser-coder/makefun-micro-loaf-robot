# Check

Gate (from RULES.txt): `/output/entry.png` a whole PNG or JPEG, at most
1 MiB (1,048,576 bytes) and 1024×1024 pixels. Entrypoint `main.py`,
run by the grader as `python3 -P -s /bot/main.py`.

## Local grader-style test (14 Dec 2026)
- Copied `main.py` alone to a read-only directory (dir 555, file 444).
- Ran twice as user `nobody`, cwd `/`, `python3 -P -s main.py` with
  `MAKEFUN_OUTPUT_DIR` pointing at a fresh writable output dir, second
  run overwriting the same output file.
- Run 1 exit 0, run 2 exit 0.
- Both runs byte-identical:
  sha256 `d71684aac3525c83041ad76705fd97ba1233722df54d2d9f8cf07c37ac39942c`.
- PNG: 1024×1024, 111,530 bytes — inside both caps (≤1024×1024,
  ≤1,048,576 bytes). PNG signature verified.
- Pure standard library (`math`, `os`, `struct`, `zlib`); no Pillow or
  other third-party packages, no randomness, no network.
- Output fallback chain: `$MAKEFUN_OUTPUT_DIR/entry.png`, then
  `/output/entry.png`, then beside the script; each guarded by
  `try/except OSError`, and `/output` is never deleted.
- Render inspected visually: robot, hoisted lopsided loaf, flour
  dusting/clouds, apron, squinting eye and "LOAF ACHIEVED!" sign all
  read at a glance.
