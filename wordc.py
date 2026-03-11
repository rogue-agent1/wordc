#!/usr/bin/env python3
"""wordc - Word counter and text statistics (like wc but smarter).

Single-file, zero-dependency CLI.
"""

import sys
import argparse
import re
import os
from collections import Counter


def analyze(text):
    lines = text.split("\n")
    words = text.split()
    chars = len(text)
    chars_no_space = len(text.replace(" ", "").replace("\n", "").replace("\t", ""))
    sentences = len(re.findall(r'[.!?]+', text))
    paragraphs = len(re.findall(r'\n\s*\n', text)) + (1 if text.strip() else 0)
    # Reading time (~238 wpm average)
    read_min = len(words) / 238
    # Unique words
    word_list = [w.lower().strip(".,!?;:\"'()[]") for w in words]
    unique = len(set(word_list))
    return {
        "lines": len(lines), "words": len(words), "chars": chars,
        "chars_no_space": chars_no_space, "sentences": sentences,
        "paragraphs": paragraphs, "unique_words": unique,
        "read_min": read_min, "word_list": word_list,
    }


def cmd_count(args):
    if args.files:
        total = {"lines": 0, "words": 0, "chars": 0}
        for f in args.files:
            try:
                text = open(f).read()
                stats = analyze(text)
                print(f"  {stats['lines']:7d} {stats['words']:7d} {stats['chars']:7d}  {f}")
                total["lines"] += stats["lines"]
                total["words"] += stats["words"]
                total["chars"] += stats["chars"]
            except (IOError, PermissionError) as e:
                print(f"  Error: {f}: {e}")
        if len(args.files) > 1:
            print(f"  {total['lines']:7d} {total['words']:7d} {total['chars']:7d}  total")
    else:
        text = sys.stdin.read()
        stats = analyze(text)
        print(f"  {stats['lines']:7d} {stats['words']:7d} {stats['chars']:7d}")


def cmd_stats(args):
    text = open(args.file).read() if args.file else sys.stdin.read()
    s = analyze(text)
    print(f"  Lines:       {s['lines']:,}")
    print(f"  Words:       {s['words']:,}")
    print(f"  Characters:  {s['chars']:,} ({s['chars_no_space']:,} no spaces)")
    print(f"  Sentences:   {s['sentences']:,}")
    print(f"  Paragraphs:  {s['paragraphs']:,}")
    print(f"  Unique:      {s['unique_words']:,} ({s['unique_words']/max(s['words'],1)*100:.0f}%)")
    print(f"  Read time:   {s['read_min']:.1f} min")
    if s['sentences']:
        print(f"  Avg words/sentence: {s['words']/s['sentences']:.1f}")


def cmd_freq(args):
    text = open(args.file).read() if args.file else sys.stdin.read()
    s = analyze(text)
    counter = Counter(s["word_list"])
    for word, count in counter.most_common(args.top):
        bar = "█" * min(count, 20)
        print(f"  {count:5d}  {bar}  {word}")


def main():
    p = argparse.ArgumentParser(prog="wordc", description="Word counter and text stats")
    sub = p.add_subparsers(dest="cmd")
    s = sub.add_parser("count", aliases=["c"], help="Count lines/words/chars")
    s.add_argument("files", nargs="*")
    s = sub.add_parser("stats", aliases=["s"], help="Full statistics")
    s.add_argument("-f", "--file")
    s = sub.add_parser("freq", help="Word frequency")
    s.add_argument("-f", "--file"); s.add_argument("-n", "--top", type=int, default=20)
    args = p.parse_args()
    if not args.cmd: p.print_help(); return 1
    cmds = {"count": cmd_count, "c": cmd_count, "stats": cmd_stats, "s": cmd_stats, "freq": cmd_freq}
    return cmds[args.cmd](args) or 0


if __name__ == "__main__":
    sys.exit(main())
