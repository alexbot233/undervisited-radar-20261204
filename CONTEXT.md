# Context

## The brief

"Entrants build an offline program that reads one JSON snapshot of Roblox game records and writes a ranked shortlist of game ids. Only games below 25,000 total visits may appear in the output; the program must decide which of them are genuinely on the way up rather than carried by a single spike. Entries are graded on hidden simulated snapshots where the outcome is known: the games that passed 100,000 visits within the following 30 days. Partial credit for each correct pick and for putting the strongest picks first; weeks where nothing broke out are graded on an empty list."

## Judge scoring criteria

"For the picks L (in their order) and the snapshot's breakouts T: a pick at rank i (1 for the first) earns 1 / log2(i + 1) when it is a breakout and nothing when it is not. The score is the sum of what the picks earn, divided by the sum of 1 / log2(i + 1) over the ranks i from 1 to whichever is larger: the number of picks, or the number of breakouts (at most 10). When nothing broke out, an empty list scores 1 and any pick scores 0. Every wrong pick costs; listing extra games costs points. A test passes at score bars of 0.2, 0.4 or 0.6; weeks where nothing broke out pass only with an empty list."

## Public Roblox popularity data leads

- Roblox's Recommended-For-You discovery algorithm (activated March 2025) ranks on engagement quality — qualified play-through rate, weekly playtime, co-play — not raw popularity, and it flipped the Top 20: brand-new games went from 1.3% to ~60% of Top-20 visits within months (Dubit analysis).
- Public trackers (vexu.gg, rostats.io, rovitals.com, gameanalytics.com 2026 benchmark report) show durable breakouts differ from two-week spikes by: favourites growth keeping pace with visits, weekday troughs rising with peaks, session length holding up (median game session ~9.8 min, p90 ~14.7 min), and settle level 30–50% of peak vs under 10% for spikes.
- Growth velocity relative to game size is the main algorithmic boost signal ("Up and Coming" sort).
