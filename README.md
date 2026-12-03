# STEMEd+ Lists (the STEMEd+ Groups board)

**Live page:** https://stemedplus.github.io/stemed-lists/ (it was at /stemed-groups/; that address forwards here)

On STEMEd+ Commons, groups are used as email lists and nothing else: join one and every post comes by email,
reply by email to answer. This page is their front door. It has three parts:

1. **Find a list.** Every public and private STEMEd+ group, with:
   - its purpose and discipline and topic tags from the shared STEMEd+ lists;
   - a Join (or Ask to join) button that opens it on stemedplus.org;
   - for public lists, the member count and **"Members here are also on"**: up to three other lists sharing at
     least two members. Only counts are kept, never names, and private lists' members are never read.
2. **Check your lists.** Someone enters their STEMEd+ username or profile link. The page reads their public
   profile, in their browser, and shows which lists they are on, with a button for each one they are not on.
   If they have no profile, or their Knowledge Commons account isn't part of STEMEd+ yet, it says so and links
   to the sign-up. Nothing is stored.
3. **Set up a list.** For organizations, projects, and communities. Points to the List Builder in Start Here,
   with the manual steps (All Email default, forum on, a second moderator) folded below.

Every STEMEd+ member also gets the monthly STEMEd+ roundup from the Atlas, so members don't need a list of
their own to hear STEMEd+ news.

GitHub can't join a group for anyone: joining needs the person signed in on stemedplus.org. The page gets
them to that last click.

## Where the data comes from

| What | Source | When |
| --- | --- | --- |
| The group list | `https://stemedplus.org/wp-json/buddypress/v1/groups?group_type=stemedplus` (public) | Daily, by GitHub Actions |
| A person's groups and STEMEd+ membership | `https://stemedplus.profile.hcommons.org/api/v1/members/<username>/` (public) | Live, in the visitor's browser |

Hidden groups never appear. Demonstration and test groups are left out (`SKIP_SLUGS` and `SKIP_NAMES` in
`stemed_groups/groups.py`). If stemedplus.org can't be read, the build keeps the last published list.

## Files

- `stemed_groups/groups.py`: reads and tidies the group list
- `stemed_groups/build.py`: writes `groups.json` and copies the page (`python -m stemed_groups --out output`)
- `stemed_groups/tagging.py`, `stemedplus_disciplines.json`, `stemedplus_topics.json`: the shared STEMEd+
  disciplines and topics, the same copies the Atlas uses
- `site/index.html`: the page; the menu bar, footer, icon and visit counter are refreshed from
  [stemedplus-theme](https://github.com/stemedplus/stemedplus-theme) on every build
- `tests/`: `python -m unittest discover -s tests -t .`

## License

MIT. Manrope font: SIL Open Font License (`site/manrope-OFL.txt`).
