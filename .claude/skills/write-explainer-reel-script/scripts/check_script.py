"""Report the spoken length of a script draft.

Usage:
    uv run python .claude/skills/write-explainer-reel-script/scripts/check_script.py <draft.md> [--language Taglish] [--wps 2.25]

Reads the lines under "## Teleprompter" and prints the spoken words, the rough length in seconds, the number of
paragraphs, and any line over 12 words (more than one breath).

How fast people speak depends on the language. The speed comes from, in this order: --wps, --language, the
profile's script_language. English counts 2.5 words per second and Taglish 2.25. Any other language starts at
2.5 and says so: for a better number, divide the words in one of the creator's own videos by its seconds and
pass it as --wps.

It only reports and never fails a draft: sounding natural comes before the word count.
"""
import argparse
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
# Spoken words per second, for the languages we have a number for.
SPEED = {"english": 2.5, "taglish": 2.25}
DEFAULT_WPS = 2.5
# Scripts written without spaces between words: a word count says nothing about their length.
NO_SPACES = re.compile(r"[฀-๿぀-ヿ㐀-䶿一-鿿]")


def words(s):
    # a hyphenated word ("i-save", "naka-save") is one spoken word
    return [w for w in re.findall(r"[\w']+(?:-[\w']+)*", s) if w.strip("'-")]


def teleprompter(text):
    """The paragraphs under '## Teleprompter', each a list of lines."""
    paras, inside, gap = [], False, True
    for line in text.splitlines():
        head = re.match(r"^#{1,6}\s+(.*)$", line)
        if head:
            inside, gap = "teleprompter" in head.group(1).lower(), True
        elif inside and line.strip():
            if gap:
                paras.append([])
            paras[-1].append(line.strip())
            gap = False
        elif inside:
            gap = True
    return paras


def profile_language():
    """The profile's script_language, or '' when there is no profile yet (or it can't be read)."""
    try:
        sys.path.insert(0, os.path.join(ROOT, "core", "scripts"))
        import creator_profile
        return creator_profile.parse()[0].get("script_language", "")
    except Exception:
        return ""


def speed(wps, language):
    """(words per second, where that number came from)."""
    if wps:
        return wps, "set with --wps"
    language = (language or profile_language()).strip()
    if not language:
        return DEFAULT_WPS, "no script language set; a rough guess"
    known = SPEED.get(language.lower())
    if known:
        return known, language
    return DEFAULT_WPS, f"a rough guess: no speed known for {language}. Pass --wps from one of the creator's own videos"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("draft")
    ap.add_argument("--language", help="the script language (default: the profile's script_language)")
    ap.add_argument("--wps", type=float, help="spoken words per second (default: by language)")
    a = ap.parse_args()
    with open(a.draft, encoding="utf-8") as f:
        paras = teleprompter(f.read())
    lines = [l for p in paras for l in p]
    if not lines:
        sys.exit('no lines found under a "## Teleprompter" heading')
    if NO_SPACES.search(" ".join(lines)):
        print("This script is written without spaces between words, so words can't be counted.")
        print("Read it out loud with a timer to get its length.")
        print(f"Paragraphs: {len(paras)}")
        return
    wps, source = speed(a.wps, a.language)
    n = sum(len(words(l)) for l in lines)
    secs = round(n / wps)
    print(f"Spoken words: {n}")
    print(f"Length: about {secs} seconds ({secs // 60}:{secs % 60:02d}) at {wps:g} words per second ({source})")
    print(f"Paragraphs: {len(paras)}")
    long_lines = [l for l in lines if len(words(l)) > 12]
    print(f"Lines over 12 words: {len(long_lines)}")
    for l in long_lines:
        print(f"  {l}")


if __name__ == "__main__":
    main()
