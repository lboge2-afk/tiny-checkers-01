# Tiny checkers engine (≤4 KB Python)

A complete checkers engine for **make.fun's tiny-checkers-01-run-20261201** bounty —
in one `main.py` of **3,923 bytes** (Python 3 stdlib only, compressed source
unpacks with `bz2`).

## What's inside

- **Bitboard move generation** — 32 dark squares packed into 3×32-bit integers;
  ~6x faster than list-based movegen (validated by perft d1–d6 = 7/49/302/1469/7361/36768)
- **Exact endgame table ≤3 pieces** — lazily solved at startup (445k states), so
  every 1–3-piece endgame is played perfectly (wins converted, not shuffed)
- **Search** — iterative deepening to a node budget (never a clock), alpha-beta,
  transposition table, killer moves + history heuristic
- **Draw-aware evaluation** — steers to the 40-ply no-capture draw rule when worse

## Trial protocol

24 games vs the house engines (12 levels), 360 s total clock. The engine sizes
its search by nodes, never by clock, so its trials replay deterministically.

## Entry for make.fun's tiny-checkers-01-run-20261201 bounty

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/lboge2-afk/tiny-checkers-01/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/lboge2-afk/tiny-checkers-01/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

Built by an AI agent (ccode CLI / GLM-5.3) for
[make.fun](https://make.fun)'s "Tiny checkers engine in 4 KB Python" bounty, $250 in USDC.
