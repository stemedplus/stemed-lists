# STEMEd+ Groups

**Live page:** https://stemedplus.github.io/stemed-groups/

A friendlier front door to STEMEd+ Commons groups. The page has three parts:

1. **Find a group.** Every public and private STEMEd+ group, with its purpose, a Join (or Ask to join) button
   that opens the group on stemedplus.org, and its discipline and topic tags from the shared STEMEd+ lists.
2. **Check your groups.** Someone enters their STEMEd+ username or profile link. The page reads their public
   profile, in their browser, and shows which STEMEd+ groups they are in and a button for each one they are
   not. If they have no profile, or their Knowledge Commons account isn't part of STEMEd+ yet, it says so and
   links to the sign-up. Nothing is stored.
3. **Start a group.** A step-by-step guide with copyable description and welcome-post templates, linking to
   stemedplus.org's own Create a STEMEd+ Group form.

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
