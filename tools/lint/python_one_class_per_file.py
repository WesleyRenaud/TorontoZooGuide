from __future__ import annotations

import ast
from pathlib import Path
from typing import Any

from api.app_string_provider import AppStringProvider
from tools.lint.project_root import ProjectRoot
from tools.lint.python_class_file_name_style import PythonClassFileNameStyle
from tools.lint.python_lint_config import PythonLintConfig
from tools.lint.python_lint_paths import PythonLintPaths
from tools.lint.python_module_loop_style import PythonModuleLoopStyle
from tools.lint.python_one_class_file_selection import PythonOneClassFileSelection


class PythonOneClassPerFile():
   ROOT = ProjectRoot.find()
   SHARED_ENUMS_CATALOG_PATH = PythonOneClassFileSelection.SHARED_ENUMS_CATALOG_PATH


   @classmethod
   def get_display_path( cls, path: Path ) -> str:
      return PythonLintPaths.get_display_path( path, cls.ROOT )


   @classmethod
   def load_config( cls ) -> dict[ str, Any ]:
      return PythonLintConfig.load_section( cls.ROOT, 'tzg_python_one_class_per_file' )


   @classmethod
   def load_shared_enum_python_modules( cls ) -> set[ str ]:
      return PythonOneClassFileSelection.load_shared_enum_python_modules()


   @classmethod
   def snake_to_pascal( cls, stem: str ) -> str:
      return PythonClassFileNameStyle.snake_to_pascal( stem )


   @classmethod
   def is_excluded_path( cls, path: Path, patterns: list[ str ] ) -> bool:
      return PythonOneClassFileSelection.is_excluded_path( path, patterns )


   @classmethod
   def assigned_names( cls, node: ast.AST ) -> list[ str ]:
      return PythonModuleLoopStyle.assigned_names( node )


   @classmethod
   def names_loaded_in( cls, node: ast.AST ) -> set[ str ]:
      return PythonModuleLoopStyle.names_loaded_in( node )


   @classmethod
   def outside_class_violations( cls, path: Path ) -> list[ str ]:
      return PythonModuleLoopStyle.outside_class_violations( path )


   @classmethod
   def class_names( cls, path: Path ) -> list[ str ]:
      return PythonClassFileNameStyle.class_names(
         PythonClassFileNameStyle.parse_module( path ) )


   @classmethod
   def check_file( cls, path: Path ) -> list[ str ]:
      return PythonClassFileNameStyle.check_file( path )


   @classmethod
   def iter_python_files( cls, include: list[ str ] ) -> list[ Path ]:
      return PythonOneClassFileSelection.iter_python_files( include )


   @classmethod
   def file_violations(
         cls,
         path: Path,
         excluded_patterns: list[ str ],
         shared_enum_modules: set[ str ] ) -> list[ str ]:
      violations = cls.outside_class_violations( path )

      if PythonOneClassFileSelection.skips_class_check(
            path,
            excluded_patterns,
            shared_enum_modules ):
         return violations

      try:
         violations.extend( cls.check_file( path ) )
      except ValueError as error:
         violations.append( str( error ) )

      return violations


   @classmethod
   def collect_violations(
         cls,
         include: list[ str ],
         excluded_patterns: list[ str ],
         shared_enum_modules: set[ str ] ) -> list[ str ]:
      violations: list[ str ] = []

      for path in cls.iter_python_files( include ):
         if PythonOneClassFileSelection.is_skipped_file( path ):
            continue

         violations.extend( cls.file_violations(
            path,
            excluded_patterns,
            shared_enum_modules ) )

      return violations


   @classmethod
   def report_violations( cls, violations: list[ str ] ) -> int:
      if not violations:
         return 0

      for violation in violations:
         print( violation )

      print( AppStringProvider.format(
         'lint.messages.foundOneClassViolations',
         count=len( violations ) ) )
      return 1


   @classmethod
   def main( cls ) -> int:
      config = cls.load_config()
      include = config.get( 'include', [ 'api/**/*.py', 'tools/checks/**/*.py', 'tools/fix/**/*.py' ] )
      excluded_patterns = config.get( 'exclude', [] )
      shared_enum_modules = cls.load_shared_enum_python_modules()

      return cls.report_violations( cls.collect_violations(
         include,
         excluded_patterns,
         shared_enum_modules ) )


if __name__ == '__main__':
   raise SystemExit( PythonOneClassPerFile.main() )
