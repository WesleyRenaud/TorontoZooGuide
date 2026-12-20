from __future__ import annotations

from fnmatch import fnmatch
from pathlib import Path, PurePosixPath

from tools.lint.project_root import ProjectRoot
from tools.lint.python_lint_paths import PythonLintPaths


class PythonNamespaceFileSelection():
   ROOT = ProjectRoot.find()


   @classmethod
   def get_display_path( cls, path: Path ) -> str:
      return PythonLintPaths.get_display_path( path, cls.ROOT )


   @classmethod
   def is_excluded_path( cls, path: Path, patterns: list[ str ] ) -> bool:
      display_path = cls.get_display_path( path )

      for pattern in patterns:
         if PurePosixPath( display_path ).match( pattern ):
            return True

         if fnmatch( display_path, pattern ):
            return True

      return False
