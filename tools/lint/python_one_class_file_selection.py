from __future__ import annotations

from fnmatch import fnmatch
import json
from pathlib import Path, PurePosixPath

from tools.lint.project_root import ProjectRoot
from tools.lint.python_lint_paths import PythonLintPaths


class PythonOneClassFileSelection():
   ROOT = ProjectRoot.find()
   SHARED_ENUMS_CATALOG_PATH = ROOT / 'shared' / 'enums' / 'catalog.json'
   SKIPPED_FILE_NAMES = ( '__init__.py', '__main__.py' )


   @classmethod
   def get_display_path( cls, path: Path ) -> str:
      return PythonLintPaths.get_display_path( path, cls.ROOT )


   @classmethod
   def load_shared_enum_python_modules( cls ) -> set[ str ]:
      if not cls.SHARED_ENUMS_CATALOG_PATH.exists():
         return set()

      catalog = json.loads( cls.SHARED_ENUMS_CATALOG_PATH.read_text( encoding='utf-8' ) )
      return {
         entry[ 'pythonModule' ]
         for entry in catalog.get( 'enums', [] )
         if isinstance( entry.get( 'pythonModule' ), str )
      }


   @classmethod
   def is_excluded_path( cls, path: Path, patterns: list[ str ] ) -> bool:
      display_path = cls.get_display_path( path )

      for pattern in patterns:
         if PurePosixPath( display_path ).match( pattern ):
            return True

         if fnmatch( display_path, pattern ):
            return True

      return False


   @classmethod
   def iter_python_files( cls, include: list[ str ] ) -> list[ Path ]:
      paths: set[ Path ] = set()

      for pattern in include:
         paths.update( cls.ROOT.glob( pattern ) )

      return sorted( paths )


   @classmethod
   def is_skipped_file( cls, path: Path ) -> bool:
      return path.name in cls.SKIPPED_FILE_NAMES


   @classmethod
   def skips_class_check(
         cls,
         path: Path,
         excluded_patterns: list[ str ],
         shared_enum_modules: set[ str ] ) -> bool:
      if cls.get_display_path( path ) in shared_enum_modules:
         return True

      return cls.is_excluded_path( path, excluded_patterns )
