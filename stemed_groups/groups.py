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


# Only id and username are asked for: some members' full profiles make the API fail with a server error, and any
# page that includes them fails too. With just these two fields every page reads.
MEMBERS = API + "/{id}/members?per_page=100&page={page}&_fields=id,user_login"
PAGE = 100
MIN_SHARED = 2                                             # one shared person (often a site admin) isn't a link


def member_logins(group_id: int, get=fetch, max_pages: int = 100) -> set:
    """Usernames in a public group, read 100 at a time. Used only to count members and shared members:
    no names are kept."""
    out, page = set(), 1
    while page <= max_pages:
        batch = get(MEMBERS.format(id=group_id, page=page))
        if not isinstance(batch, list):
            break
        out |= {str(m.get("user_login") or m.get("id")) for m in batch if isinstance(m, dict)}
        if len(batch) < PAGE:
            break
        page += 1
    return out


def add_related(listed: list, get=fetch) -> list:
    """Give each public list its member count and the other lists it shares members with (counts only).
    Private lists' members aren't public, so they get neither. If a list's members can't be read, it is skipped."""
    members = {}
    for g in listed:
        if g.get("status") != "public":
            continue
        try:
            members[g["id"]] = member_logins(g["id"], get)
        except Exception:
            continue
    for g in listed:
        mine = members.get(g["id"])
        if mine is None:
            continue
        g["members"] = len(mine)
        related = []
        for other in listed:
            theirs = members.get(other["id"])
            if other is g or theirs is None:
                continue
            shared = len(mine & theirs)
            if shared >= MIN_SHARED:
                related.append({"id": other["id"], "name": other["name"], "shared": shared})
        g["related"] = sorted(related, key=lambda r: -r["shared"])[:3]
    return listed

