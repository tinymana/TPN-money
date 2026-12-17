# How the show works

1. `show/markets.py` collects the numbers. Each one is kept with its date and source. A move that's too big to be real is refused and the last good number stays until it's too old.
2. `show/program.py` builds the market segments out of those numbers. Barry's jokes around them come from `show/lines.py`, and there are many versions of each so they don't repeat.
3. The rest comes from the scripts in `episodes/shelf/`, plus anything you put in `episodes/mine/`.
4. New disasters, explainers and penthouse stories are written in the Claude app and arrive with updates. The key on the PC is only for answering viewers. If you raise `new_segments_per_day` above 0, Claude writes new parts by itself. A second model reads each one against the facts and turns away anything invented, mislabeled, unkind, badly added up or that sounds like advice. The program checks every figure again by itself.
5. The streaming PC records Barry's voice ahead of time. Just before a market segment airs, the program looks at its numbers again. If one's changed, the segment's thrown away and made fresh.
6. The studio page plays it all: his mouth follows the sound, the cameras change by themselves, and the two monitors behind him show the same real numbers as the ticker.

## When something breaks

| What | What happens |
|---|---|
| A source is down | the last number stays, with its date, until it's too old. Then it disappears |
| Every source is down | the market segments rest and the scripts carry the show |
| No Claude key, or the day's 25 cents are spent | the scripts carry the show |
| The picture stops | the watchdog restarts it |

Anything that needs you is on the dashboard, in plain words.

## Writing your own

Copy any file in `episodes/shelf/` into `episodes/mine/` and change it. Put `fact` on a line that's true and `satire` on a line that's Barry. Facts need a source at the top.
