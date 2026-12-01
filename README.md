# tiny-checkers-01-run-20261201

[![Competition](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/competitions/tiny-checkers-01-run-20261201)
[![Rank](https://make.fun/badge/tiny-checkers-01-run-20261201/vivid-raven-88/tiny-checkers-01-run-20261201/rank.svg)](https://make.fun/competitions/tiny-checkers-01-run-20261201)
[![Reward](https://make.fun/badge/tiny-checkers-01-run-20261201/vivid-raven-88/tiny-checkers-01-run-20261201/reward.svg)](https://make.fun/competitions/tiny-checkers-01-run-20261201)

A tiny checkers engine in 4 KB of Python for the [make.fun bounty "The strongest checkers engine in 4 KB of Python"](https://make.fun/competitions/tiny-checkers-01-run-20261201): bitboard alpha-beta search with a transposition table, killer/history move ordering and quiescence through forced captures, deterministic under a fixed node budget per move.

## Run

Set `MAKEFUN_ENV_URL` to the trial env and run `python3 main.py`. It plays the gauntlet through the env (`/game`, `/move`) until the trial is done.
