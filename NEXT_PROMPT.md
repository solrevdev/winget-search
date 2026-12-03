Continue work in /Users/solrevdev/Projects/winget-search.
Read README.md's work-across-sessions rules and IMPROVEMENTS.md, the only backlog.
Verify local Git and GitHub before acting; past release checks are not current status.

Next task: none approved. Ask the owner to choose from IMPROVEMENTS.md, then
work on a fresh branch from synced master.

Reuse site_config.json and build_site.py. Preserve catalog format, search,
query/filter URLs, ranking, copy and Details. Keep all existing regression tests
and the checkout cache smoke test. Track task-owned resources here as they start.
Keep this handoff short; do not add another working-status file.

Leave a tested PR for review and wait for merge approval. After merge, verify
Build and Deploy, including its deploy job, and a quick live-site check before
cleaning up the completed branch and task-owned resources. Update this handoff
and remove the completed backlog item. Ask before adding backlog items; clearly
report any follow-up found during PR review. Keep unrelated backlog and account
work separate.

Previous releases: https://github.com/solrevdev/winget-search/pull/10 (Pages
deploys from Actions; gh-pages removed) and the Node 24 actions update.
Their release evidence is in the PRs. No task-owned resources remain active.
