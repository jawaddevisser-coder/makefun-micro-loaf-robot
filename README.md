# Loaf Achieved: A Flour-Dusted Robot's First Sourdough

[![make.fun](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/jawaddevisser-coder/makefun-micro-loaf-robot/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/jawaddevisser-coder/makefun-micro-loaf-robot/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

Bounty: [make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

A tiny teal kitchen robot — chef hat knocked sideways, face and apron
dusted white, one amber eye glowing and the other squinting with pride —
hoists a hilariously lopsided sourdough loaf over its head on a wooden
board. The loaf sags to one side, crumbs escape, flour clouds drift, a
tipped flour sack and rolling pin tell the story of the fight, and a
little wooden sign lands the punchline: LOAF ACHIEVED!

`main.py` is pure Python standard library: signed-distance shapes with
soft edges painted into an RGB buffer, written as a 1024×1024 PNG via
`zlib` + `struct`. No third-party packages, no randomness, no network —
the same bytes on every run.

Run it with:

```sh
python3 -P -s main.py
```

It writes `entry.png` to `$MAKEFUN_OUTPUT_DIR`, else `/output`, else the
script's own directory.
