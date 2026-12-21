from __future__ import annotations

import ast
from pathlib import Path
import sys
from typing import Any

from api.app_string_provider import AppStringProvider
from tools.lint.project_root import ProjectRoot
from tools.lint.python_lint_config import PythonLintConfig
from tools.lint.python_lint_paths import PythonLintPaths
from tools.lint.python_repeated_fixture_literal_style import PythonRepeatedFixtureLiteralStyle
from tools.lint.python_unit_test_date_key_style import PythonUnitTestDateKeyStyle
from tools.lint.python_unit_test_display_clock_style import PythonUnitTestDisplayClockStyle
from tools.lint.python_unit_test_display_date_style import PythonUnitTestDisplayDateStyle
from tools.lint.python_unit_test_file_style import PythonUnitTestFileStyle
from tools.lint.python_unit_test_helper_grouping_style import PythonUnitTestHelperGroupingStyle
from tools.lint.python_unit_test_name_style import PythonUnitTestNameStyle
from tools.lint.python_unit_test_spacing_style import PythonUnitTestSpacingStyle
from tools.lint.python_unit_test_syntax_style import PythonUnitTestSyntaxStyle
from tools.lint.python_unit_test_time_key_style import PythonUnitTestTimeKeyStyle


class PythonUnitTestStyle():
   ROOT = ProjectRoot.find()
   SHOULD_FIX = '--fix' in sys.argv


   @classmethod
   def get_display_path( cls, path: Path ) -> str:
      return PythonLintPaths.get_display_path( path, cls.ROOT )


   @classmethod
   def load_config( cls ) -> dict[ str, Any ]:
      return PythonLintConfig.load_section( cls.ROOT, 'tzg_python_unit_tests' )


   @classmethod
   def is_excluded_path( cls, path: Path, patterns: list[ str ] ) -> bool:
      return PythonLintPaths.is_excluded_path( path, patterns, cls.ROOT )


   @classmethod
   def iter_test_files( cls, include: list[ str ] ) -> list[ Path ]:
      paths: set[ Path ] = set()

      for pattern in include:
         paths.update( cls.ROOT.glob( pattern ) )

      return sorted( paths )


   @classmethod
   def main( cls ) -> int:
      config = cls.load_config()
      include = config.get( 'include', [ 'tests/api/**/*.py' ] )
      exclude = config.get( 'exclude', [ 'tests/api/api_test_support/**' ] )
      test_paths = [
         path
         for path in cls.iter_test_files( include )
         if not cls.is_excluded_path( path, exclude )
      ]

      if cls.SHOULD_FIX:
         for path in test_paths:
            PythonRepeatedFixtureLiteralStyle.fix_repeated_fixture_literals( path )

      violations: list[ str ] = []
      violations.extend( PythonUnitTestFileStyle.check_test_file_names( test_paths ) )
      syntax_paths = list( dict.fromkeys( [
         *test_paths,
         *cls.iter_test_files( [ 'tests/**/*.py' ] ),
      ] ) )
      file_texts: dict[ Path, str ] = {}
      trees: dict[ Path, ast.AST ] = {}

      for path in syntax_paths:
         display_path = cls.get_display_path( path )

         try:
            file_text = path.read_text()
            file_texts[ path ] = file_text
            trees[ path ] = ast.parse( file_text )
         except SyntaxError as error:
            violations.append( AppStringProvider.format(
               'lint.messages.syntaxError',
               path=display_path,
               error=error ) )

      for path in test_paths:
         tree = trees.get( path )

         if tree == None:
            continue

         violations.extend( PythonUnitTestDisplayClockStyle.check_display_clocks( path, tree ) )
         violations.extend( PythonUnitTestDisplayDateStyle.check_display_dates( path, tree ) )
         violations.extend( PythonUnitTestDateKeyStyle.check_date_keys( path, tree ) )
         violations.extend( PythonUnitTestTimeKeyStyle.check_time_keys( path, tree ) )
         violations.extend( PythonRepeatedFixtureLiteralStyle.check_repeated_fixture_literals( path, tree ) )
         violations.extend( PythonUnitTestNameStyle.check_test_function_names( path, tree ) )
         violations.extend( PythonUnitTestSpacingStyle.check_test_spacing( path, file_texts[ path ], tree ) )
         violations.extend( PythonUnitTestHelperGroupingStyle.check_helper_grouping( path, tree ) )

      named_test_paths = set( test_paths )

      for path in cls.iter_test_files( [ 'tests/**/*.py' ] ):
         tree = trees.get( path )

         if tree == None:
            continue

         violations.extend( PythonUnitTestSyntaxStyle.check_test_syntax(
            path,
            tree,
            check_nested_definitions=path in named_test_paths ) )

      if not violations:
         return 0

      for violation in violations:
         print( violation )

      print( AppStringProvider.format(
         'lint.messages.foundUnitTestViolations',
         count=len( violations ) ) )
      return 1


if __name__ == '__main__':
   raise SystemExit( PythonUnitTestStyle.main() )
