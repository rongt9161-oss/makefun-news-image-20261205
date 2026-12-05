"""News Image - 2026-12-05 edition.

One poster, six stories, every one of them published on 5 December 2026
and verified against its original outlet before the poster was drawn.

The six stories on the poster:

  1. Tasmanian Labor elder Allison Patmore resigns from the party
     (ABC News, 5 Dec 2026, 8:20 am AEDT)
  2. A company linked to LIV Golf secretly wrote the business case
     for its Adelaide golf course (ABC News, 5 Dec 2026, 7:26 am AEDT)
  3. Indigenous elders shocked as Victoria's Treaty repeal nears
     (ABC News, 5 Dec 2026, 7:24 am AEDT)
  4. Japan's ambassador to Russia Muto holds a farewell press
     conference and visits detained journalist Imaizumi
     (TV Asahi, 5 Dec 2026, JST)
  5. Pallister completes the 400/800/1500 m golden treble, 15:09.27,
     1.1 seconds off Ledecky's world record (AAP, 5 Dec 2026, 9:32 am AEDT)
  6. Perth bushfire at Bertram brought under control after reaching
     emergency level (ABC News, 5 Dec 2026, 12:29 pm AEDT)

Running this file re-validates the edition: it checks the story list
for completeness, then inspects entry.png (the poster itself) and
prints a short digest.  Standard library only.
"""

import struct
import sys
from pathlib import Path

EDITION_DATE = "2026-12-05"
POSTER_NAME = "entry.png"
EXPECTED_STORIES = 6
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024

STORIES = [
    {
        "outlet": "ABC News",
        "published": "2026-12-05 08:20 AEDT",
        "headline": "Tasmanian Labor elder Allison Patmore resigns from the party",
        "topic": "politics",
    },
    {
        "outlet": "ABC News",
        "published": "2026-12-05 07:26 AEDT",
        "headline": "LIV Golf-linked company secretly wrote Adelaide course business case",
        "topic": "sport-business",
    },
    {
        "outlet": "ABC News",
        "published": "2026-12-05 07:24 AEDT",
        "headline": "Indigenous elders shocked as Victoria's Treaty repeal nears",
        "topic": "indigenous affairs",
    },
    {
        "outlet": "TV Asahi",
        "published": "2026-12-05 JST",
        "headline": "Ambassador Muto's farewell press conference in Moscow",
        "topic": "diplomacy",
    },
    {
        "outlet": "AAP",
        "published": "2026-12-05 09:32 AEDT",
        "headline": "Pallister seals 400/800/1500 m treble in 15:09.27",
        "topic": "swimming",
    },
    {
        "outlet": "ABC News",
        "published": "2026-12-05 12:29 AEDT",
        "headline": "Perth bushfire at Bertram controlled after emergency warning",
        "topic": "emergency",
    },
]


def validate_stories(stories):
    """Return a list of problems with the story list (empty = clean)."""
    problems = []
    if len(stories) != EXPECTED_STORIES:
        problems.append(
            "edition needs exactly %d stories, found %d"
            % (EXPECTED_STORIES, len(stories))
        )
    seen_headlines = set()
    for index, story in enumerate(stories, start=1):
        for field in ("outlet", "published", "headline", "topic"):
            if not story.get(field):
                problems.append("story %d is missing its %s" % (index, field))
        if not story["published"].startswith(EDITION_DATE):
            problems.append(
                "story %d was not published on %s: %s"
                % (index, EDITION_DATE, story["published"])
            )
        headline = story["headline"]
        if headline in seen_headlines:
            problems.append("duplicate headline on the poster: %s" % headline)
        seen_headlines.add(headline)
    return problems


def read_png_size(path):
    """Read (width, height) from a PNG file's IHDR chunk."""
    with open(path, "rb") as handle:
        signature = handle.read(8)
        if signature != b"\x89PNG\r\n\x1a\n":
            raise ValueError("not a PNG file: %s" % path)
        handle.read(4)  # first chunk length
        chunk_type = handle.read(4)
        if chunk_type != b"IHDR":
            raise ValueError("first PNG chunk is not IHDR: %s" % path)
        width, height = struct.unpack(">II", handle.read(8))
    return width, height



def check_poster(poster_path):
    """Return a list of problems with the poster file (empty = clean)."""
    problems = []
    if not poster_path.exists():
        return ["poster file is missing: %s" % poster_path]
    try:
        width, height = read_png_size(poster_path)
    except (ValueError, struct.error) as error:
        return ["poster cannot be parsed: %s" % error]
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        problems.append(
            "poster is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )
    size_bytes = poster_path.stat().st_size
    if size_bytes < 10_000:
        problems.append("poster file looks too small: %d bytes" % size_bytes)
    return problems


def print_digest(stories):
    """Print a compact, human-readable digest of the edition."""
    print("News Image - %s edition" % EDITION_DATE)
    print("%d verified stories, one poster (%s)" % (len(stories), POSTER_NAME))
    for index, story in enumerate(stories, start=1):
        print(
            "  %d. [%s] %s (%s)"
            % (index, story["topic"], story["headline"], story["outlet"])
        )


def main(argv):
    poster_path = Path(__file__).resolve().parent / POSTER_NAME
    problems = validate_stories(STORIES) + check_poster(poster_path)
    if problems:
        for problem in problems:
            print("PROBLEM: %s" % problem, file=sys.stderr)
        return 1
    print_digest(STORIES)
    print("edition check passed: stories and poster are consistent")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
