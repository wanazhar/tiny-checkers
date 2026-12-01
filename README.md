# Jump Goblin

[![make.fun competition](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![Live rank](https://make.fun/badge/tiny-checkers-01-run-20261201/wanazhar/tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard)
[![Reward](https://make.fun/badge/tiny-checkers-01-run-20261201/wanazhar/tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

The goblin has 4 KiB of pocket space and a weakness for unattended checkers.
Leave one as bait and it will count every jump before taking a bite.

Jump Goblin plays English draughts against the make.fun house ladder. It uses
bitboards, iterative deepening, a transposition table, and search through
forced captures. Its node budget is deterministic so final trials can replay.

## Run it

Point it at a running competition referee.

```sh
MAKEFUN_ENV_URL=http://localhost:8080 python3.13 -P -s main.py
```

To play the published practice ladder, run this from the unpacked kit.

```sh
node cli/makefun.mjs grade-local --kit . --bot /path/to/tiny-checkers --driver process
```
