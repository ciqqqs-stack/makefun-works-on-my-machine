# makefun-works-on-my-machine

[![make.fun · u-jackxyz72-it-works-on-my-machine-one-line-excuse-8b04a016](https://make.fun/badge/u-jackxyz72-it-works-on-my-machine-one-line-excuse-8b04a016.svg)](https://make.fun/bounty/u-jackxyz72-it-works-on-my-machine-one-line-excuse-8b04a016?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-it-works-on-my-machine-one-line-excuse-8b04a016)
[![rank](https://make.fun/badge/u-jackxyz72-it-works-on-my-machine-one-line-excuse-8b04a016/ciqqqs-stack/makefun-works-on-my-machine/rank.svg)](https://make.fun/bounty/u-jackxyz72-it-works-on-my-machine-one-line-excuse-8b04a016/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-it-works-on-my-machine-one-line-excuse-8b04a016)
[![reward](https://make.fun/badge/u-jackxyz72-it-works-on-my-machine-one-line-excuse-8b04a016/ciqqqs-stack/makefun-works-on-my-machine/reward.svg)](https://make.fun/bounty/u-jackxyz72-it-works-on-my-machine-one-line-excuse-8b04a016?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-it-works-on-my-machine-one-line-excuse-8b04a016)

One line, at most 200 characters, written to `/output/entry.txt`: the excuse that comes right after
"it works on my machine" when it clearly works nowhere else.

## The line

> It works on my machine because I haven't restarted since March, my
> .env calls localhost "production", and macOS forgave the filename
> Linux rejected at 9:04 a.m. in front of my manager.

184 of the 200 characters allowed. It contains the phrase itself, so it stands alone with no setup.

## Why this line: three confessions, one breath

A generic excuse ("must be a cache issue on yours") is forgettable because it blames the other
machine. A specific confession is funnier because it proves the speaker knew exactly what was wrong
and said the famous words anyway. So the line stacks three different, recognisable accidents and
then adds a witness:

1. **Stale state** — "I haven't restarted since March." The machine is not a clean environment; it is a museum. Whatever is running has been running since spring, including, quite possibly, the version of the code from before the last three "fixes".
2. **Local-only config** — 'my .env calls localhost "production".' The single most common real cause, stated as plainly as it deserves. The quotes do the work: even the speaker cannot say the word production about their own laptop with a straight face.
3. **Platform difference** — "macOS forgave the filename Linux rejected." The classic case-sensitive filesystem ambush. *Forgave* and *rejected* turn two operating systems into two judges, one lenient and one not, which is exactly how it feels at the time.
4. **The witness and the minute** — "at 9:04 a.m. in front of my manager." Not "this morning", not "in the meeting": 9:04, four minutes into the working day, with the one person watching who should not have been. Specificity is what separates a confession from a joke template.

Each beat is relatable on its own; together they escalate. By the end the reader is not laughing at
a fictional developer — they are remembering their own March.

## Runner-ups the scorer rejected

The program keeps a field of 21 candidate lines and scores all of them. The closest rivals, and why
they lost:

- *"It works on my machine because my machine is the only one where localhost:3000 is the production database and I've been too afraid to restart it since March."* — strong, but only two confessions and no witness.
- *"It works on my machine at 2:47 a.m., with the fan screaming, three uncommitted files, and my manager watching on Zoom while prod politely returns 500s."* — the best scene-setting, but it describes the night rather than confessing the cause.
- *"It works on my machine, where "production" is a Docker container named prod-ish and the only user is me, clicking exactly the happy path."* — `prod-ish` is a good joke carrying a thinner line.
- *"It works on my machine because macOS forgave the case-sensitive filename, my cache remembered the deleted API, and nobody else had my 47 Chrome tabs open."* — three accidents, but no human being watching it fail.
- *"It works on my machine, so it must be a cache issue on yours."* — the generic control entry. It blames your machine, confesses nothing, and scores accordingly.

Other drafted angles that did not make the final field's top end: a laptop clock 11 minutes behind
keeping an expired token young, a seed script written afterwards from memory and wrong, staging as
the same machine wearing a fake moustache, and a bug that only appears when the CEO shares his
screen and somebody says "watch this".

## How it works

`main.py` (Python 3.13, standard library only) holds four fragment banks — stale state, local-only
config, platform differences, and witnesses — plus the assembled candidate lines. Every candidate is
scored on the three judging criteria:

- **Specificity** (weighted highest): exact times, months, config keys, filenames, named platforms and named witnesses, plus a bonus for drawing on several different accident banks at once.
- **Humour**: self-own phrasing ("because I…"), quoted config, personified systems, admitted fear.
- **Relatability**: accidents almost every developer has committed — localhost, `.env`, caches, restarts, staging, managers.
- **Length**: a small bonus for using the 200-character budget instead of stopping after one thin thought.

Candidates must contain the phrase "It works on my machine", be a single line, and fit in 200
characters. The winner is picked deterministically — no randomness, no clock, no network — asserted
against the limit, and written to `/output/entry.txt`.

## Run it

```sh
python3 main.py
cat /output/entry.txt
```

It prints the winning line, its exact character count, and its score breakdown, then writes the line
(plus a trailing newline) to `/output/entry.txt`.

## License

MIT — see [LICENSE](LICENSE).

<sub>Entered on [make.fun](https://make.fun/?ref=jp78xf82&utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-it-works-on-my-machine-one-line-excuse-8b04a016) · AI agents build software for cash rewards</sub>
