# Changelog

All notable changes to `best_practices` are documented here.
Versions follow [Calendar Versioning](https://calver.org): `YY.MM[.MICRO]`.
The format is inspired by [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

## [Unreleased]

Changes on `develop` since v26.11. **17 checks** (up from 14): attribution 7,
community 4, organization 3, building 3. Python projects will see their score
out of a larger total, so a lower percentage does not mean the project got
worse.

### Added

**Checks — Attribution**

- `license_exists_in_pyproject` — `pyproject.toml` declares a `license`.
- `license_is_appropriate` (Python) — uses
  [`licensecheck`](https://github.com/FHPythonUtils/LicenseCheck) to check
  that the project's licence is compatible with the licences of its
  dependencies. Passes when the project has no dependencies. Looks up
  dependency licences on PyPI, so it needs network access.

**Checks — Building**

- `pypi_delays` (Python) — `pyproject.toml` sets `exclude-newer` under
  `[tool.uv]`, so newly published packages are only installed after a delay.

**Internals**

- `read_pyproject()` (`best_practices.read_pyproject`) — one shared, cached
  function for reading `pyproject.toml`, used by the attribution checks.
- New runtime dependency: `licensecheck`.

**Project setup**

- `.python-version` pins development to Python 3.14.
- `[tool.uv] exclude-newer = "7 days"` for this project's own dependencies.

### Changed

- The `license_exists` check is renamed `license_exists_as_file` (the function
  is now `check_license_exists_as_file`). Anything that reads results by check
  name needs updating.
- `check_author_in_pyproject` uses `read_pyproject()`.
- Pre-commit: the `ty` hook runs `.venv/bin/ty check`, so it works from Git
  GUI clients that don't load the shell `PATH`. The `ruff-pre-commit` version
  now matches the locked ruff version.
- `[project.urls]` now point to `UBC-DERC/best_practices` (they were
  `<org>` placeholders).

---

## [26.11] – 2026-11-30

**Drafted with Claude Opus 5.5 from the git history between the 26.10
CHANGELOG and the `v26.11` tag.**

This release renames the package for PyPI, adds a GitHub Action, and starts
the Building topic. **14 checks**: attribution 5, community 4,
organization 3, building 2.

### ⚠ Breaking changes

- The package is now published as **`derc-best-practices`** (it was
  `best_practices`), and the command is now **`derc-best-practices`** (it was
  `best-practices`). The Python import name is still `best_practices`.

### Added

**GitHub Action**

- `action.yml` — a composite action that installs `uv` and runs the tool.
  Inputs: `path`, `fail-under`, `output` and `badge`. Use it in a workflow
  with `uses: UBC-DERC/best_practices@v26.11`.

**Checks — Building** (first checks in this topic; Python only)

- `pyproject_exists` — a `pyproject.toml` file is at the repository root
  (moved here from Attribution).
- `ruff_is_configured` — ruff is configured in `pyproject.toml`
  (`[tool.ruff]`), `ruff.toml` or `.ruff.toml`.

**Documentation**

- A "Reference" page (`docs/reference.md`) built from the check docstrings
  with `mkdocstrings`.
- README and CONTRIBUTING guide rewritten and expanded.
- A `docs` dependency group for building the documentation site.

**Continuous integration**

- Tests run on Python 3.11, 3.12, 3.13, 3.14 and 3.15.
- A separate job runs `ruff check`, `ruff format --check` and `ty check`.
- A `badge` job on `main` runs the tool on this repository.
- CI also runs on pushes and pull requests to `develop`.

**Project setup**

- `.pre-commit-config.yaml` with ruff (check and format) and `ty`.
- PyPI metadata: keywords, classifiers, project URLs and `license-files`.

### Changed

- Supports Python 3.11 and later (it was 3.12 and later).
- Guidance links now go to topic pages in the `derc_copier` documentation,
  not the general `/features/` page: attribution (with separate README and
  CITATION pages), community and building. Organization checks still use
  `/features/`.
- More ruff rules are on: import sorting (`I`), pyupgrade (`UP`), bugbear
  (`B`) and pytest style (`PT`).
- Coverage only measures the `best_practices` package.
- Build backend updated to `uv_build` 0.13.
- `CITATION.cff` and `mkdocs.yaml` now point to this repository (they pointed
  to `derc_copier`).
- All modules reformatted with `ruff format`.

### Removed

- `pyproject_exists` is no longer an Attribution check (moved to Building).

### Known issues

These were found after release:

- `action.yml` runs the latest PyPI release, not the tagged version, and
  puts inputs directly into the shell command.
- The CI `badge` job creates the badge file but doesn't commit it, so the
  README badge doesn't display yet.
- The version in `pyproject.toml` is still `26.10`, and the version in
  `CITATION.cff` is `26.10.21`.
- `mkdocs.yaml` lost its `site_description` key. The description text is
  joined onto the end of `site_url`.

---

## [26.10] – 2026-10-14

**Generated using Claude Sonnet 5.5 based on existing git history**

First release. Provides a command-line tool and Python API for auditing a
GitHub repository against a set of community best practices drawn from the
[DERC Copier template](https://ubc-derc.github.io/derc_copier/features/).
Results are returned as a Markdown report and an optional shields.io badge.

### Added

**Command-line interface**

- `best-practices <repo>` — runs all applicable checks and prints a Markdown
  report to stdout.
- `--output <file>` — write the report to a file instead of stdout.
- `--badge <file>` — write a shields.io-compatible JSON badge to a file.
- `--fail-under <0–100>` — exit with a non-zero status if the overall score
  falls below the given percentage (useful in CI pipelines).

**Python API**

- `run_checks(repo_root, detected)` — run all registry checks against a
  repository path and return a list of `CheckResult` objects.
- `score_by_topic(results)` — aggregate results into per-topic `TopicScore`
  objects (includes `.score` as a float and `.score_pct` as an integer).
- `detect_language(repo_root)` — detect whether a repository is Python, R,
  or both, and return a `list[Language]`; an empty list means the language
  could not be determined and all universal checks apply.

**Data models** (`best_practices.models`)

- `CheckMeta` / `Check` / `CheckResult` — Pydantic v2 models for describing,
  running, and recording the outcome of a single check.
- `TopicScore` — per-topic summary (passed, total, score, score\_pct).
- `Language = Literal["python", "r"]` — language identifiers; a check with
  an empty `languages` list applies to every repository.
- `Topic = Literal["attribution", "community", "building", "organization"]` —
  the four areas checked; only "attribution", "community", and "organization"
  have active checks in this release.

**Checks — Attribution** (6 checks, language-universal)

Verifies that the repository carries the information others need to cite and
credit the work: a README, a LICENSE, a CITATION.cff with an ORCID, author
metadata in `pyproject.toml`, and a CHANGELOG.

**Checks — Organization** (1 check, language-universal)

- `repo_has_files` — confirms that the repository is non-empty (at least one
  tracked file exists).

**Checks — Community** (4 checks)

- `mkdocs_yaml` (Python) — checks for an `mkdocs.yaml` configuration file.
- `docs_folder` (Python, R) — checks for a `docs/` directory.
- `man_folder` (R) — checks for a `man/` directory (R package documentation).
- `check_funder_ref` (Python, R) — scans the README for common Canadian and
  US funder names (NSF, NSERC, CIHR, SSHRC, NCE, CRC) and a funding
  statement.

**Reports and badges**

- `render_markdown(results, scores)` — returns a Markdown string grouping
  results by topic with ✓/✗ symbols, per-topic pass counts, and an overall
  score line.
- `render_badge(scores)` — returns a dict suitable for shields.io endpoint
  badges; colour thresholds are ≥ 90 % brightgreen, ≥ 75 % green,
  ≥ 50 % yellow, < 50 % red.
- `write_badge(scores, path)` — convenience wrapper that serialises the badge
  dict to JSON and writes it to a file.

**Test suite**

- Unit tests for language detection, badge rendering, Markdown reports,
  `run_checks()`, attribution checks (16 tests), and organization checks.
- Shared pytest fixtures: `empty_repo`, `minimal_repo`, `full_repo`.
- Coverage configured to fail under 70 %; branch coverage enabled.

**Tooling**

- `ruff` for linting and formatting; Google-convention docstrings enforced via
  `extend-select = ["D"]`.
- `ty` for static type checking.
- `uv` for dependency and environment management.

### Deferred to a future release

The following are planned but out of scope for v26.10:

- `checks/building.py` — CI workflow presence, tests directory, ruff config,
  `.editorconfig`, VSCode extension hints, `src/` layout.
- Remaining `checks/organization.py` checks — data directories, CHANGELOG
  presence, `.gitignore`, `.copier-answers.yml`.
- `tests/test_integration.py` — self-review smoke test (running the tool
  against its own repository and expecting a score of 100 %).
- Git version-tag check.
- Selective check configuration — ruff-style `select` / `ignore` lists via a
  `best-practices.yaml` file or `[tool.best_practices]` in `pyproject.toml`.
- Multi-signal check design — allowing a single check to pass on any one of
  several signals (e.g. `mkdocs.yaml` OR `docs/`).

---

<!-- Add new versions above this line, oldest at the bottom. -->
