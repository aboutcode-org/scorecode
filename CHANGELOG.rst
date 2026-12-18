Changelog
=========


v0.1.0 - 2026-12-18
-------------------

- Security: match the repository hosts and paths exactly, so a lookalike host such as
  ``github.com.example.org`` no longer receives the Scorecard data of another repository.
  See GHSA-mh4m-978c-6m4x.
- ``fetch_scorecard`` raises a ``ValueError`` for an unsupported platform, owner or
  repository name.
- ``fetch_scorecard_info`` returns None when the Scorecard API has no data for the
  repository.
- Score the repository URLs ending with ``.git``.
- Remove the repository existence check: ``extract_repo_info`` no longer sends a request
  to the repository host and its ``check_url_existence`` argument is removed.
- Keep only HTTPS documentation URLs.
- Parse the Scorecard dates as UTC.
- Require Python 3.12 or later. Requests is the only runtime dependency, and Django is an
  optional ``django`` extra.
- Django mixins: ``scoring_tool_documentation_url`` is a ``URLField`` of 1024 characters.
  Projects using the mixins need a migration.

v0.0.4 - 2025-07-12
-------------------

Added parsing score date functionality to `PackageScoreMixin`

v0.0.3 - 2025-02-24
-------------------

Patch Release of scorecode to fix checks in scorecard data.

v0.0.2 - 2024-08-23
-------------------

Patch Release of scorecode to fix package name.

v0.0.1 - 2024-08-23
-------------------

Initial release of scorecode

- Abstract models to store data for a score and all it's checks
  Created models like PackageScore, ScorecardCheck for saving OSSF scorecard
  data.
- Django mixins to be used in SCIO and purldb
- Fetch Scorecard data for github and gitlab urls.
- Add test scripts to check for different repos scorecard data.
- Add files from Skeleton for packaging, CI and others.
