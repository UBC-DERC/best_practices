""".Read in a pyproject file.

Returns:
    _dict[str, Any]_: _A dict of the pyproject file._
"""

import tomllib
from functools import lru_cache
from pathlib import Path
from typing import Any


@lru_cache(maxsize=12)
def read_pyproject(repo_root: Path) -> dict[str, Any] | None:
    """Read in the PyProject documentation.

    Args:
        repo_root (Path): _The project's root folder._

    Returns:
        dict[str, Any] | None: _The structured pyproject file_
    """
    pyproject = repo_root / "pyproject.toml"
    if not pyproject.is_file():
        return None
    try:
        data: dict[str, Any] = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError:
        return None
    return data
