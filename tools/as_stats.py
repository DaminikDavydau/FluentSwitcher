"""Auto-switch statistics from FluentSwitcher's journal (log/autoswitch*.log).

Journal events (this fork writes them untranslated):
  switched       - the program switched a word by itself
  switched back  - the user undid that switch ("fix last word" right after it): a WRONG switch
  by hand        - the user fixed a word the program left alone: a MISSED switch
                   (note "...the switch was right" - the undo before it was a slip: the switch counts as right again)

Usage: python as_stats.py [--log-dir DIR] [--days N] [--top N]
"""
import argparse
import collections
import datetime as dt
import os
import pathlib
import re

LINE = re.compile(
    r"^(?P<ts>\d\d\.\d\d\.\d{4} \d\d:\d\d:\d\d)  (?P<ev>switched back|switched|by hand)\s+"
    r"(?P<src>.*?) \u2192 (?P<dst>.*?)  \((?P<app>[^)]*)\)(?:  \[(?P<note>.*)\])?$"
)
DEFAULT_DIR = pathlib.Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "FluentSwitcher" / "log"


def read_events(log_dir):
    files = sorted(log_dir.glob("autoswitch*.log"), key=lambda p: p.stat().st_mtime)
    for f in files:
        for raw in f.read_text(encoding="utf-8", errors="replace").splitlines():
            m = LINE.match(raw.strip())
            if m:
                d = m.groupdict()
                d["ts"] = dt.datetime.strptime(d["ts"], "%d.%m.%Y %H:%M:%S")
                yield d


def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--log-dir", type=pathlib.Path, default=DEFAULT_DIR)
    ap.add_argument("--days", type=float, default=None, help="only the last N days")
    ap.add_argument("--top", type=int, default=30, help="how many words to list")
    a = ap.parse_args()

    events = list(read_events(a.log_dir))
    if a.days is not None:
        since = dt.datetime.now() - dt.timedelta(days=a.days)
        events = [e for e in events if e["ts"] >= since]
    if not events:
        print(f"No journal entries in {a.log_dir}")
        return

    switched = [e for e in events if e["ev"] == "switched"]
    back = [e for e in events if e["ev"] == "switched back"]
    hand = [e for e in events if e["ev"] == "by hand"]
    slips = [e for e in hand if e["note"] and "the switch was right" in e["note"]]
    ignored = [e for e in hand if e["note"] and "not counted" in e["note"]]
    missed = [e for e in hand if e not in slips and e not in ignored]

    # An undo that was a slip: the same word fixed again right after it (the slip's "typed" is the undo's result).
    slipped = []
    for sl in slips:
        for b in reversed(back):
            if b["ts"] <= sl["ts"] and b["dst"] == sl["src"] and b not in slipped:
                slipped.append(b)
                break
    back = [b for b in back if b not in slipped]
    wrong = len(back)
    right = len(switched) - wrong
    period = f"{events[0]['ts']:%d.%m.%Y %H:%M} - {events[-1]['ts']:%d.%m.%Y %H:%M}"
    print(f"Period: {period}")
    print(f"Auto-switched:        {len(switched)}")
    print(f"  right:              {right}")
    print(f"  wrong (undone):     {wrong}")
    if switched:
        print(f"  precision:          {right / len(switched):.1%}")
    print(f"Missed (fixed by hand): {len(missed)}")
    if right + len(missed):
        print(f"Recall:               {right / (right + len(missed)):.1%}")

    def table(title, rows, fmt):
        if not rows:
            return
        print(f"\n{title}:")
        cnt = collections.Counter(fmt(e) for e in rows)
        for k, n in cnt.most_common(a.top):
            print(f"  {n:>3}  {k}")

    # Wrong: "there" (what the program produced) -> "typed" (what the user meant).
    table("Wrong switches (what it made -> what you meant)", back,
          lambda e: f"{e['src']} -> {e['dst']}  ({e['app']})")
    table("Missed (typed -> fixed)", missed, lambda e: f"{e['src']} -> {e['dst']}  ({e['app']})")


if __name__ == "__main__":
    main()
