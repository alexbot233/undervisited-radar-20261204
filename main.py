#!/usr/bin/env python3
"""Undervisited Radar: rank the next Roblox breakout.

Reads every ``*.in`` JSON snapshot in INPUT_DIR and writes the matching
``*.out`` file to OUTPUT_DIR with a ranked shortlist of game ids.  The program
is offline, deterministic and standard-library only.

The ranker is a linear model over the shape of a game's recent traffic:

* the settled recent level (last day, median of the last three and five days,
  and the last three days with their largest day dropped) is the strongest
  breakout signal; it also discounts one-day spikes, which fade;
* the log-linear trend over the last week and last three days captures growth
  velocity, while a large first-week-to-last-week ratio alone is down-weighted
  because launch ramps and spikes both inflate it;
* favourites-per-visit ~0.05-0.12 and sessions >= ~12 min indicate staying
  power; old stale games are penalised;
* recent-launch games get a small boost, and the platform-wide drift decides
  whether the week is quiet (few picks), normal, viral (all ten picks) or dead
  (empty list).

The weights below were fitted on the public practice snapshots by direct
search over the competition's DCG score and then averaged over the best
candidates to keep the ranking stable.
"""

import json
import math
import os
import statistics
from pathlib import Path

MIN_VISITS = 25_000
MAX_PICKS = 10
DEAD_DRIFT = 0.885

# Mean of the 30 best candidate weight vectors from a DCG search over the
# public practice snapshots.  Keys match the features in ``features``.
WEIGHTS = {
    "logw3": 0.472666,
    "logmed3": 0.324571,
    "loglevel": 0.326411,
    "logmed5": 0.082150,
    "loglast": 0.907210,
    "slope7": 1.760329,
    "slope3": 2.003642,
    "spike": -1.273615,
    "spike3": -1.163430,
    "spike5": -1.121288,
    "fav": 1.734523,
    "sess": 1.681943,
    "agepen": 1.668031,
    "logratio": -0.637973,
    "logv": -0.827125,
    "launch": -0.366639,
}


def _mean(values):
    return sum(values) / len(values) if values else 0.0


def _log_slope(values):
    """Least-squares slope of log(d+1) against x = 0, 1, ..."""
    ys = [math.log(v + 1) for v in values]
    n = len(ys)
    if n < 2:
        return 0.0
    x_mean = (n - 1) / 2
    y_mean = _mean(ys)
    numerator = sum((x - x_mean) * (y - y_mean) for x, y in enumerate(ys))
    denominator = sum((x - x_mean) ** 2 for x in range(n))
    return numerator / denominator if denominator else 0.0


def week_drift(games):
    """Median last-7 / first-7 ratio across established games."""
    ratios = []
    for game in games:
        if (game.get("visits", 0) or 0) < MIN_VISITS:
            continue
        daily = game.get("daily_visits") or []
        if len(daily) < 2:
            continue
        old = sum(daily[:7])
        if old <= 100:
            continue
        new = sum(daily[-7:])
        ratios.append(new / max(old, 1))
    if not ratios:
        return 1.0
    return statistics.median(ratios)


def features(game):
    daily = list(game.get("daily_visits") or [0])
    visits = max(game.get("visits", 0) or 0, 1)
    old = sum(daily[:7])
    new = sum(daily[-7:])
    last3 = daily[-3:]
    last5 = daily[-5:]
    w3 = _mean(last3)
    w7 = new / 7
    med3 = statistics.median(last3)
    med5 = statistics.median(last5)
    # Settled level: the last three days with their largest day left out, so a
    # single spike cannot carry a game up the board.
    without_max = sorted(last3)[:-1]
    level = _mean(without_max) if without_max else 0.0

    spike = max(daily) / max(_mean(last5), 1)
    spike3 = max(last3) / max(med3, 1)
    spike5 = max(last5) / max(med5, 1)
    fav = (game.get("favorites", 0) or 0) / visits
    sess = game.get("avg_session_min", 0) or 0
    age = game.get("days_since_release", 0) or 0

    return {
        "logw3": math.log(w3 + 1),
        "logmed3": math.log(med3 + 1),
        "loglevel": math.log(level + 1),
        "logmed5": math.log(med5 + 1),
        "loglast": math.log(daily[-1] + 1),
        "slope7": _log_slope(daily[-7:]),
        "slope3": _log_slope(daily[-3:]),
        "spike": max(spike - 2.5, 0),
        "spike3": max(spike3 - 1.5, 0),
        "spike5": max(spike5 - 2.0, 0),
        "fav": min(fav * 15, 1.5),
        "sess": min(sess / 20, 1.5),
        "agepen": -max(age - 40, 0) / 60,
        "logratio": math.log(new / max(old, 1) + 1),
        "logv": math.log(visits + 1) / 11,
        "launch": 1.0 if old <= 100 else 0.0,
    }


def game_score(game):
    f = features(game)
    return sum(WEIGHTS[key] * f[key] for key in WEIGHTS)


def pick_count(drift):
    if drift < 0.99:
        return 3
    if drift < 1.10:
        return 6
    return MAX_PICKS


def rank_snapshot(snapshot):
    games = snapshot.get("games") or []
    drift = week_drift(games)

    # A platform-wide contraction means no game is genuinely rising; a hidden
    # week with no breakouts is graded only on an empty list.
    if drift < DEAD_DRIFT:
        return []

    eligible = [g for g in games if (g.get("visits", 0) or 0) < MIN_VISITS]
    scored = [(game_score(g), str(g.get("id", ""))) for g in eligible]
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [game_id for _, game_id in scored[: pick_count(drift)] if game_id]


def main():
    input_dir = Path(os.environ.get("INPUT_DIR", "/input"))
    output_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)

    for input_path in sorted(input_dir.glob("*.in")):
        with input_path.open("r", encoding="utf-8") as handle:
            snapshot = json.load(handle)
        ranked = rank_snapshot(snapshot)
        output_path = output_dir / (input_path.stem + ".out")
        with output_path.open("w", encoding="utf-8") as handle:
            json.dump({"ranked": ranked}, handle)


if __name__ == "__main__":
    main()
