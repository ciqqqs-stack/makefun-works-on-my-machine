#!/usr/bin/env python3
"""It Works on My Machine: One Line Excuse.

Writes exactly one line (at most 200 characters) to /output/entry.txt.

The joke is not really the phrase. Every developer has said the phrase.
The joke is the confession that follows it: the exact, embarrassing,
machine-specific accident that made the code appear to work. A generic
excuse ("must be a cache issue") loses to a specific one, because the
specific one proves the speaker knows precisely what they did wrong
and said the famous words anyway.

So this program does not hard-code a single answer and stop. It keeps
banks of confession fragments, assembles a field of candidate lines,
scores every candidate on the three things the entry is judged on --
humour, specificity and relatability -- plus a length term, and then
deterministically writes the winner. Same input, same winner, every
run: no randomness, no clock, no network, standard library only.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass

MAX_CHARS = 200
OUTPUT_PATH = "/output/entry.txt"
REQUIRED_PHRASE = "It works on my machine"

# ---------------------------------------------------------------------------
# Fragment banks
# ---------------------------------------------------------------------------
# Each bank is one flavour of machine-specific accident. The best lines
# stack two or three *different* flavours, because one accident is an
# explanation and three accidents are a confession.

STALE_STATE = [
    "I haven't restarted since March",
    "I never closed it after the March deploy",
    "my cache still remembers the deleted API",
    "one sacred terminal tab has been open since March",
    "the version that worked is still running from March",
]

LOCAL_ONLY_CONFIG = [
    'my .env calls localhost "production"',
    "my .env only exists on this laptop",
    "I hardcoded my own IP as the server",
    "production is a Docker container named prod-ish",
    "the only user is me, clicking exactly the happy path",
]

PLATFORM_DIFFERENCE = [
    "macOS forgave the filename Linux just rejected",
    "macOS forgave my case-sensitive filename",
    "my laptop clock is 11 minutes behind, so the expired token feels young",
    "it needs the font, the env var from 2022, and a file in my Downloads",
    "staging is just my machine with a fake moustache",
]

WITNESS = [
    "at 9:04 a.m. in front of my manager",
    "while the CEO shared his screen and I said \"watch this\"",
    "at 2:47 a.m. with my manager watching on Zoom",
    "the moment the client joined the call",
    "in front of everyone, at exactly 100% zoom, on a Tuesday",
]

# Hand-assembled candidates. Most are built by joining fragments from
# the banks above; a few are standalone lines kept as control entries so
# the scorer has to beat genuinely different shapes of joke, not only
# permutations of the same one.
CANDIDATES: list[str] = [
    # The triple confession: stale state + local config + platform
    # difference + a named witness at a named minute.
    (
        "It works on my machine because I haven't restarted since March, "
        'my .env calls localhost "production", and macOS forgave the '
        "filename Linux rejected at 9:04 a.m. in front of my manager."
    ),
    (
        "It works on my machine because my machine is the only one where "
        "localhost:3000 is the production database and I've been too "
        "afraid to restart it since March."
    ),
    (
        "It works on my machine — specifically the .env file on my laptop "
        "that says DATABASE_URL=localhost and a timezone I invented so "
        "the cron job fires yesterday."
    ),
    (
        "It works on my machine because macOS forgave the case-sensitive "
        "filename, my cache remembered the deleted API, and nobody else "
        "had my 47 Chrome tabs open."
    ),
    (
        "It works on my machine at 2:47 a.m., with the fan screaming, "
        "three uncommitted files, and my manager watching on Zoom while "
        "prod politely returns 500s."
    ),
    (
        "It works on my machine because I hardcoded my own IP, my own "
        "name as the admin user, and Tuesday as a valid date — happy "
        "Tuesday forever."
    ),
    (
        "It works on my machine; yours lacks the mystery folder called "
        "final_FINAL_v2, the Python I installed in 2019, and the courage "
        "to ignore that warning."
    ),
    (
        "It works on my machine because I never closed it since the "
        "March deploy, so it's still running the version that worked "
        "before I \"fixed\" it."
    ),
    (
        "It works on my machine — the demo gods blessed my cached login, "
        "my warm database, and the one CSV on my Desktop named "
        "please_work.csv."
    ),
    (
        "It works on my machine because my laptop clock is 11 minutes "
        "behind, so the expired token thinks it's still young and full "
        "of promise."
    ),
    (
        "It works on my machine, where \"production\" is a Docker "
        "container named prod-ish and the only user is me, clicking "
        "exactly the happy path."
    ),
    (
        "It works on my machine because I seeded the database by hand at "
        "midnight and wrote the seed script afterwards, from memory, "
        "wrong."
    ),
    (
        "It works on my machine; on yours it needs the font I pirated, "
        "the env var I set in 2022, and a file that only exists in my "
        "Downloads."
    ),
    (
        "It works on my machine — I just tested it 14 times, all logged "
        "in as admin, all on Wi-Fi named Home, all before anyone asked "
        "about mobile."
    ),
    (
        "It works on my machine because the bug is shy: it only appears "
        "when the CEO shares his screen, the client joins, and I say "
        "\"watch this.\""
    ),
    (
        "It works on my machine, which is less a computer than a crime "
        "scene of global packages, symlinks to deleted folders, and one "
        "sacred terminal tab."
    ),
    (
        "It works on my machine because I commented out the failing "
        "test, renamed it legacy, and promoted my laptop to \"the "
        "reference environment.\""
    ),
    (
        "It works on my machine at exactly 100% zoom, in Chrome, in "
        "English, on a Tuesday, with my headphones plugged in — remove "
        "any one and we die."
    ),
    (
        "It works on my machine; staging is just my machine with a fake "
        "moustache, so technically we tested in two environments."
    ),
    # Generic control entries: the kind of line that should lose.
    "It works on my machine, so it must be a cache issue on yours.",
    "It works on my machine. Have you tried turning yours off and on?",
]

# ---------------------------------------------------------------------------
# Scoring rubric
# ---------------------------------------------------------------------------
# Specificity markers: concrete, checkable, slightly incriminating
# details. A time, a month, a filename, a config key, a named witness.
SPECIFICITY_MARKERS = [
    r"\d{1,2}:\d{2}",          # an exact hour it broke
    r"\bMarch\b",              # an exact month it last restarted
    r"\bTuesday\b",
    r"localhost",
    r"\.env",
    r"DATABASE_URL",
    r"case-sensitive|filename",
    r"macOS",
    r"Linux",
    r"manager|CEO|client",
    r"prod\b|production",
    r"\d+",                    # any other hard number
    r'"[^"]+"',                # a quoted confession
    r"\.csv|_v2|Downloads|Desktop",
]

# Humour markers: incongruity and self-own. Quoting your own config
# back at yourself, personifying the bug, admitting fear.
HUMOUR_MARKERS = [
    r"because I\b",            # owning it, not blaming the machine
    r"afraid|shy|blessed|crime scene|moustache|prod-ish",
    r"politely|tragically|technically|forever|promise",
    r'"production"|"fixed"|"watch this"|"the reference environment"',
    r"haven't restarted|never closed|commented out",
    r"happy path|demo gods|please_work",
]

# Relatability markers: accidents almost every developer has committed
# at least once, whether or not they admitted it in the standup.
RELATABILITY_MARKERS = [
    r"localhost",
    r"\.env",
    r"cache",
    r"restart",
    r"macOS|Linux|Chrome|Wi-Fi|Zoom",
    r"manager|CEO|client",
    r"hardcoded|uncommitted|admin",
    r"staging|prod\b|production",
    r"filename|Downloads|Desktop",
]


@dataclass(frozen=True)
class Scored:
    line: str
    humour: float
    specificity: float
    relatability: float
    length_bonus: float

    @property
    def total(self) -> float:
        return (
            3.0 * self.humour
            + 4.0 * self.specificity
            + 3.0 * self.relatability
            + self.length_bonus
        )


def _count_markers(line: str, patterns: list[str]) -> int:
    """Count how many distinct marker patterns a line hits."""
    return sum(1 for pattern in patterns if re.search(pattern, line))


def _stacking_bonus(line: str) -> float:
    """Reward lines that confess several different accidents at once.

    One accident is an explanation; three unrelated accidents in one
    breath is the joke. Count how many fragment banks the line draws
    vocabulary from and reward breadth, capped so it cannot dominate.
    """
    banks_hit = 0
    lowered = line.lower()
    for bank in (STALE_STATE, LOCAL_ONLY_CONFIG, PLATFORM_DIFFERENCE, WITNESS):
        bank_words = {
            word.strip(".,\"'").lower()
            for fragment in bank
            for word in fragment.split()
            if len(word) > 4
        }
        if bank_words & set(re.findall(r"[a-z0-9_.]+", lowered)):
            banks_hit += 1
    return min(banks_hit, 4) * 0.75


def score(line: str) -> Scored:
    """Score one candidate on humour, specificity and relatability."""
    specificity = _count_markers(line, SPECIFICITY_MARKERS) + _stacking_bonus(line)
    humour = _count_markers(line, HUMOUR_MARKERS)
    relatability = _count_markers(line, RELATABILITY_MARKERS)
    # Length: a one-liner should use its budget. Reward lines that get
    # close to 200 characters without padding, and give nothing to a
    # line that stops after one thin thought.
    length_bonus = max(0.0, (len(line) - 90) / 55.0)
    return Scored(
        line=line,
        humour=float(humour),
        specificity=float(specificity),
        relatability=float(relatability),
        length_bonus=length_bonus,
    )


def eligible(line: str) -> bool:
    """A candidate must stand alone and obey the one-line budget."""
    return (
        REQUIRED_PHRASE in line
        and line == line.strip()
        and not any(ch in line for ch in "\n\r\t")
        and 0 < len(line) <= MAX_CHARS
    )


def pick_winner(candidates: list[str] = CANDIDATES) -> Scored:
    """Return the highest-scoring eligible candidate, deterministically.

    Ties break toward the longer line (more confession per character is
    rarely worse) and then lexicographically, so the result never
    depends on dictionary or set iteration order.
    """
    # De-duplicate while preserving order so a repeated candidate can
    # never gain an advantage (or waste scoring work) by appearing twice.
    unique = list(dict.fromkeys(candidates))
    scored = [score(line) for line in unique if eligible(line)]
    if not scored:
        raise ValueError("no eligible candidate lines")
    return max(scored, key=lambda s: (s.total, len(s.line), s.line))


def main() -> None:
    winner = pick_winner()
    line = winner.line

    assert REQUIRED_PHRASE in line, "line must stand alone"
    assert "\n" not in line, "entry must be a single line"
    assert len(line) <= MAX_CHARS, f"entry is {len(line)} chars, limit {MAX_CHARS}"

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as handle:
        handle.write(line + "\n")

    print(line)
    print(f"characters: {len(line)} / {MAX_CHARS}")
    print(
        "scores: "
        f"humour={winner.humour:.2f} "
        f"specificity={winner.specificity:.2f} "
        f"relatability={winner.relatability:.2f} "
        f"total={winner.total:.2f}"
    )


if __name__ == "__main__":
    main()
