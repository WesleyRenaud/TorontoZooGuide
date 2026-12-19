from __future__ import annotations

from fnmatch import fnmatch
from pathlib import Path

from tools.lint.project_root import ProjectRoot


class PythonLintPaths():
   ROOT = ProjectRoot.find()
   EXCLUDED_DIRECTORY_NAMES = { '.git', '__pycache__', 'node_modules' }


   @classmethod
   def get_display_path( cls, path: Path, root: Path ) -> str:
      try:
         return path.relative_to( root ).as_posix()

      except ValueError:
         return path.as_posix()


   @classmethod
   def has_excluded_directory( cls, path: Path ) -> bool:
      return any( part in cls.EXCLUDED_DIRECTORY_NAMES for part in path.parts )


   @classmethod
   def matches_any_pattern(
         cls,
         path: Path,
         patterns: list[ str ],
         root: Path ) -> bool:
      display_path = path.relative_to( root ).as_posix()

      for pattern in patterns:
         if fnmatch( display_path, pattern ):
            return True

      return False


   @classmethod
   def is_excluded_path(
         cls,
         path: Path,
         excluded_patterns: list[ str ],
         root: Path ) -> bool:
      if cls.has_excluded_directory( path ):
         return True

      return cls.matches_any_pattern( path, excluded_patterns, root )
