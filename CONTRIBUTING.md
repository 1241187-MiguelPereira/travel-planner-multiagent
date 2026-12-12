# Contributing

This project uses GitHub Flow and issue-based ownership. Read [AGENTS.md](AGENTS.md), the approved scope and architecture, and your assigned issue before editing. The [development project](https://github.com/users/1241187-MiguelPereira/projects/7) tracks progress (access may be restricted).

1. Confirm the issue is ready and assigned, including dependencies and permitted paths.
2. Start a short-lived branch from current `main`, e.g. `feat/fl-01`.
3. Implement and test the smallest agreed change offline. Keep shared contracts stable; request Tech Lead review for changes to them or source/runtime policies.
4. Open a focused pull request linked to its issue. Describe the change, actual test commands and results, evidence mode, known limitations and remaining work. Mark unexecuted tests NOT_RUN.
5. Obtain a human peer review and green required checks. Integrate with squash merge and delete the merged branch. Do not push directly to protected `main` or bypass review.

Use your actual configured Git identity and concise English Conventional Commit messages. Do not add AI co-authorship trailers or use an AI assistant as author or committer. AI-assisted implementation must be understood by the contributor; comply with course disclosure requirements. Never alter another contributor's authorship.

Keep secrets, raw provider payloads, private accounting, local environments and restricted datasets out of Git, issues, PRs and logs. Review course and third-party data permissions before sharing. All normal development and tests use labelled offline fixtures; authenticated live requests require separate human approval. Additional monetary exposure is EUR 0.
