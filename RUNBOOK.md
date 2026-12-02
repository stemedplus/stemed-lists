# STEMEd+ Groups runbook

**How it runs.** The "Update and publish" workflow runs once a day (10:23 UTC), on every push to `main`, and by
hand (Actions → Update and publish → Run workflow). It runs the tests, refreshes the shared STEMEd+ look,
reads the groups, and publishes to GitHub Pages. Pull requests build and test but don't publish.

**A new group doesn't show.** It appears after the next daily run, or run the workflow by hand. Check that it
is a STEMEd+ group (created from stemedplus.org, so it has the `stemedplus` group type) and isn't hidden.

**A group shouldn't show.** Add the last part of its address to `SKIP_SLUGS` in `stemed_groups/groups.py`.

**The build failed.** Open the run's log. If stemedplus.org couldn't be read, the page keeps yesterday's list
and says so at the bottom; it fixes itself on the next good run. If the tests failed, the page wasn't changed.

**"Check your groups" says it can't reach profiles.** That part reads the Knowledge Commons profile API live
in the visitor's browser. Check that
`https://stemedplus.profile.hcommons.org/api/v1/members/<a username>/` opens in a browser; if it doesn't,
the problem is on the Knowledge Commons side.

**Someone joined but still shows "Not yet".** Their profile can take a few minutes to update. Private groups
only count once a moderator approves the request.

**Shared tags changed.** Copy the newer `stemedplus_disciplines.json` and `stemedplus_topics.json` from
stemed-atlas so the two boards agree.
