"""Read the STEMEd+ groups from stemedplus.org and tidy them for the directory.

stemedplus.org runs on Knowledge Commons, whose public BuddyPress API lists every group on every Commons
network. The `group_type=stemedplus` filter keeps only STEMEd+ groups. Hidden groups never appear there.
"""
import html
import json
import re
import urllib.request

from . import tagging

API = "https://stemedplus.org/wp-json/buddypress/v1/groups"
UA = "stemed-groups (https://github.com/stemedplus/stemed-groups)"

# Demonstration and test groups that should not be listed, by the last part of their address.
SKIP_SLUGS = {"stemed-showcase-groups", "stemed-showcase-private-group", "scotts-test-group"}
SKIP_NAMES = re.compile(r"\b(?:showcase|test group)\b", re.I)
DEFAULT_AVATAR = "mystery-group"          # Knowledge Commons' placeholder picture


def page_url(page: int) -> str:
    return f"{API}?per_page=100&page={page}&group_type=stemedplus"


def fetch(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def read_all(get=fetch) -> list:
    """Every STEMEd+ group, page by page."""
    out, page = [], 1
    while True:
        batch = get(page_url(page))
        out.extend(batch)
        if len(batch) < 100:
            return out
        page += 1


def _text(value) -> str:
    if isinstance(value, dict):
        value = value.get("raw") or value.get("rendered") or ""
    value = re.sub(r"<[^>]+>", " ", value or "")
    return " ".join(html.unescape(value).split())


def tidy(raw: dict):
    """One group as the directory shows it, or None for a group that should not be listed."""
    name = _text(raw.get("name"))
    slug = raw.get("slug") or ""
    if not name or slug in SKIP_SLUGS or SKIP_NAMES.search(name):
        return None
    status = raw.get("status") or "public"
    if status == "hidden":
        return None
    about = _text(raw.get("description"))
    text = f"{name} {about}"
    sites = sorted(set(re.findall(r"https?://[a-z0-9-]+\.stemedplus\.org/?", about, re.I)))
    avatar = ((raw.get("avatar_urls") or {}).get("thumb") or "")
    return {
        "id": raw.get("id"),
        "name": name,
        "slug": slug,
        "status": status,
        "url": raw.get("link") or f"https://stemedplus.org/stemed-groups/{slug}/",
        "about": about,
        "created": (raw.get("date_created") or "")[:10],
        "active": (raw.get("last_activity") or "")[:10],
        "forum": bool(raw.get("enable_forum")),
        "site": sites[0] if sites else "",
        "avatar": "" if DEFAULT_AVATAR in avatar else avatar,
        "d": tagging.discipline_labels_for(text),
        "p": tagging.topic_ids_for(text),
    }


def directory(raws: list) -> list:
    """Listed groups: public first, then private, each by name."""
    groups = [g for g in (tidy(r) for r in raws) if g]
    return sorted(groups, key=lambda g: (g["status"] != "public", g["name"].lower()))
