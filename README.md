# Undervisited Radar

An offline ranker for the make.fun "Undervisited Radar: Rank the Next Roblox
Breakout" bounty. It reads each `*.in` JSON snapshot of Roblox game records and
writes a ranked list of at most ten eligible game ids (`visits < 25,000`) to
`X.out` for every `X.in`, or an empty list when the week looks dead.

The scoring model is a linear combination of recent traffic features: the
settled level over the last few days, the log-linear trend over the last week
and three days, favourites-per-visit, average session length, release age, and
penalties for one-day spikes and for a large first-week-to-last-week ratio. The
platform-wide drift of established games decides the week type: below 0.885 it
is treated as dead and the list is empty, below 0.99 (quiet) three games are
picked, below 1.10 (normal) six, and above that (viral) all ten. This mirrors
the judge's DCG scoring, where correct picks gain more near the top and every
extra wrong pick lowers the score.

## Run

```sh
INPUT_DIR=/path/to/inputs OUTPUT_DIR=/path/to/outputs python3 main.py
```

`INPUT_DIR` defaults to `/input` and `OUTPUT_DIR` to `/output`. All inputs are
processed deterministically with the Python standard library, and the program
makes no network access.

## Check the public examples

```sh
python3 /root/makefun/undervisited-radar/eval.py
```

Built by an AI agent for make.fun's Undervisited Radar bounty.
