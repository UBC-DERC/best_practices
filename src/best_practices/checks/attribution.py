# src/best_practices/checks/attribution.py
"""Attribution-group best-practice checks.

Checks in this module verify that a repository clearly identifies its
authors, licence, and how to cite the work. These are the first things
a reader or collaborator looks for, and are foundational to open-science
best practices.

Each check function:
  - Takes a single argument: ``repo_root`` (a ``pathlib.Path``).
  - Returns ``True`` if the practice is present, ``False`` if absent.
  - Has a full docstring with Args and Returns sections.

To add a check, write the function and append a ``Check(...)`` instance
to the ``CHECKS`` list at the bottom of this file.
"""

from pathlib import Path
from typing import Any

from licensecheck import checker, license_matrix
from licensecheck.packageinforesolver import PackageInfoManager

from best_practices.models import Check
from best_practices.read_pyproject import read_pyproject

_REFERENCE = "https://ubc-derc.github.io/derc_copier/copier/attribution/"
_README = "https://ubc-derc.github.io/derc_copier/copier/attribution/readmes/"
_CITATION = "https://ubc-derc.github.io/derc_copier/copier/attribution/citation/"

# ---------------------------------------------------------------------------
# Check functions
# ---------------------------------------------------------------------------


def check_readme_exists(repo_root: Path) -> bool:
    """Return True if README.md exists at the repository root.

    A README is the front page of a project: it tells visitors what the
    project does and how to get started. Its absence is the single most
    common barrier to reuse.

    Args:
        repo_root: Path to the root of the repository being evaluated.

    Returns:
        True if ``README.md`` is present at the repository root.
    """
    return (repo_root / "README.md").is_file()


def check_citation_exists(repo_root: Path) -> bool:
    """Return True if CITATION.cff exists at the repository root.

    A ``CITATION.cff`` file (Citation File Format) tells users exactly how
    to cite the software. GitHub and Zenodo both recognise the format and
    surface it automatically.

    Args:
        repo_root: Path to the root of the repository being evaluated.

    Returns:
        True if ``CITATION.cff`` is present at the repository root.
    """
    return (repo_root / "CITATION.cff").is_file()


def check_license_exists_as_file(repo_root: Path) -> bool:
    """Return True if a licence file exists at the repository root.

    Without an explicit licence, software is legally "all rights reserved"
    even when publicly visible. Any of the common naming conventions is
    accepted: ``LICENSE``, ``LICENSE.md``, or ``LICENSE.txt``.

    Args:
        repo_root: Path to the root of the repository being evaluated.

    Returns:
        True if at least one recognised licence filename is present.
    """
    candidates = ["LICENSE", "LICENSE.md", "LICENSE.txt"]
    return any((repo_root / name).is_file() for name in candidates)


def check_license_exists_in_pyproject(repo_root: Path) -> bool:
    """Return True if a licence file exists at the repository root.

    Without an explicit licence, software is legally "all rights reserved"
    even when publicly visible. Any of the common naming conventions is
    accepted: ``LICENSE``, ``LICENSE.md``, or ``LICENSE.txt``.

    Args:
        repo_root: Path to the root of the repository being evaluated.

    Returns:
        True if at least one recognised licence filename is present.
    """
    pyproject: dict[str, Any] | None = read_pyproject(repo_root)
    if pyproject is None:
        return False
    else:
        project = pyproject.get("project")
    if project is None:
        return False
    return project.get("license") is not None


def check_license_has_no_conflicts(repo_root: Path) -> bool:
    """Returns True if there are no license conflicts.

    Sometimes package licenses can conflict. For example,
    applying an overly restrictive license on something that is
    meant to be reshared may result in a conflict. Here we look
    at the packages that are loaded, and their licenses and then
    return True/False if there is a conflict.

    Args:
      repo_root: Path to the root of the repository being evaluated.

    Returns:
      True if there are no license conflicts.
    """
    _REQ_FILES = ["requirements.txt", "pyproject.toml"]

    pyproject = read_pyproject(repo_root)
    if pyproject is None:
        return False
    else:
        project = pyproject.get("project")
    if project is None:
        return False
    project_dep = project.get("dependencies", {})
    if len(project_dep) == 0:
        # There are no dependencies yet, so we have no conflicts.
        return True
    incompatible = checker.check(
        requirements_paths={str(repo_root / "pyproject.toml")},
        groups=set(),
        extras=set(),
        this_license=license_matrix.licenseType(project.get("license")).pop(),
        package_info_manager=PackageInfoManager(),
    )
    return not incompatible[0]


def check_author_in_pyproject(repo_root: Path) -> bool:
    """Return True if pyproject.toml declares at least one author.

    A package without an author entry makes it impossible for users to
    know who to contact or how to credit the work. The check reads the
    ``[project.authors]`` array defined in PEP 621.

    Returns False (without raising) if ``pyproject.toml`` is absent,
    unreadable, or does not contain a ``[project]`` table.

    Args:
        repo_root: Path to the root of the repository being evaluated.

    Returns:
        True if ``project.authors`` exists and contains at least one entry.
    """
    data = read_pyproject(repo_root)
    if data is None:
        return False
    authors = data.get("project", {}).get("authors", [])
    return len(authors) > 0


def check_orcid_in_citation(repo_root: Path) -> bool:
    """Return True if CITATION.cff contains an ORCID identifier.

    An ORCID (Open Researcher and Contributor ID) is a persistent
    identifier for researchers. Including one in the citation file
    disambiguates authors and supports automated credit tracking.

    Returns False (without raising) if ``CITATION.cff`` is absent.

    Args:
        repo_root: Path to the root of the repository being evaluated.

    Returns:
        True if ``CITATION.cff`` is present and contains the string
        ``"orcid:"``.
    """
    citation = repo_root / "CITATION.cff"
    if not citation.is_file():
        return False
    return "orcid:" in citation.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Check registry for this module
# ---------------------------------------------------------------------------

CHECKS: list[Check] = [
    Check(
        name="readme_exists",
        description="README.md is present at the repository root.",
        topic="attribution",
        reference=_README,
        method=check_readme_exists,
    ),
    Check(
        name="citation_exists",
        description="CITATION.cff is present at the repository root.",
        topic="attribution",
        reference=_CITATION,
        method=check_citation_exists,
    ),
    Check(
        name="license_exists_as_file",
        description="A licence file (LICENSE, LICENSE.md, or LICENSE.txt) is present.",
        topic="attribution",
        reference=_REFERENCE,
        method=check_license_exists_as_file,
    ),
    Check(
        name="license_exists_in_pyproject",
        description="A licence tag exists in the pyproject.toml.",
        topic="attribution",
        reference=_REFERENCE,
        languages=["python"],
        method=check_license_exists_in_pyproject,
    ),
    Check(
        name="license_is_appropriate",
        description="Is the applied license for the project free from conflicts.",
        topic="attribution",
        reference=_REFERENCE,
        method=check_license_has_no_conflicts,
        languages=["python"],
    ),
    Check(
        name="author_in_pyproject",
        description="pyproject.toml declares at least one author in [project.authors].",
        topic="attribution",
        reference=_REFERENCE,
        method=check_author_in_pyproject,
        languages=["python"],
    ),
    Check(
        name="orcid_in_citation",
        description="CITATION.cff includes an ORCID identifier for at least one author.",
        topic="attribution",
        reference=_CITATION,
        method=check_orcid_in_citation,
    ),
]
