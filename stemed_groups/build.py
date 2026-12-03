"""Build the STEMEd+ Groups page: groups.json plus the static page and its assets.

    python -m stemed_groups --out output                 read stemedplus.org
    python -m stemed_groups --out output --from FILE     read a saved copy of the API answer (tests)

If stemedplus.org can't be read, the build keeps the groups from the last published groups.json, so the
page never goes blank because of one bad night.
"""
import argparse
import datetime as dt
import json
import shutil
import sys
from pathlib import Path

from . import groups, tagging

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = "https://stemedplus.github.io/stemed-lists/"
OLD_SITE_URL = "https://stemedplus.github.io/stemed-groups/"   # the address before the board was renamed


def gather(from_file=None, previous=None):
    """(groups, status). status says whether today's read worked."""
    try:
        if from_file:
            raws = json.loads(Path(from_file).read_text(encoding="utf-8"))
        else:
            raws = groups.read_all()
        return groups.directory(raws), {"ok": True, "read": len(raws)}
    except Exception as e:                                   # keep yesterday's list rather than an empty page
        old = []
        try:
            old = previous() if previous else []
        except Exception:
            pass
        return old, {"ok": False, "error": f"{type(e).__name__}: {e}"[:300], "kept": len(old)}


def _previous():
    try:
        return groups.fetch(SITE_URL + "groups.json").get("groups", [])
    except Exception:                                         # the first run at the new address
        return groups.fetch(OLD_SITE_URL + "groups.json").get("groups", [])


def build(out: Path, from_file=None, now=None) -> dict:
    now = now or dt.datetime.now(dt.timezone.utc)
    found, status = gather(from_file, None if from_file else _previous)
    if status.get("ok") and not from_file:
        groups.add_related(found)                            # member counts and related lists (counts only)
    data = {
        "generated": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status": status,
        "groups": found,
        "disciplines": [d["label"] for d in tagging.disciplines()],
        "topics": [{"id": t["id"], "label": t["label"]} for t in tagging.topics()],
    }
    out.mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "site").iterdir():
        if f.is_file():
            shutil.copy2(f, out / f.name)
    (out / "groups.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return data


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default="output")
    ap.add_argument("--from", dest="from_file")
    a = ap.parse_args(argv)
    data = build(Path(a.out), a.from_file)
    s = data["status"]
    print(f"{len(data['groups'])} groups listed" + ("" if s["ok"] else f" (kept from last time: {s['error']})"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
