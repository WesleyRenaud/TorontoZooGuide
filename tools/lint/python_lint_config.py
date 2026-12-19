from __future__ import annotations

from pathlib import Path
import tomllib
from typing import Any


class PythonLintConfig():
   PYPROJECT_FILE_NAME = 'pyproject.toml'


   @classmethod
   def load_section( cls, root: Path, section: str ) -> dict[ str, Any ]:
      pyproject_path = root / cls.PYPROJECT_FILE_NAME

      if not pyproject_path.exists():
         return {}

      return (
         tomllib.loads( pyproject_path.read_text() )
         .get( 'tool', {} )
         .get( section, {} )
      )
