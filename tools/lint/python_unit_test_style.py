from __future__ import annotations

import ast
from fnmatch import fnmatch
from pathlib import Path
import re
import tomllib
from typing import Any

from tools.lint.project_root import ProjectRoot


class PythonUnitTestStyle():
   FULL_TEST_NAME_RE = re.compile(
      r'^Test_[A-Z][A-Za-z0-9]*_Test[A-Za-z0-9][A-Za-z0-9]*_Expect[A-Za-z0-9][A-Za-z0-9]*$' )
   PARAMETRIZED_TEST_NAME_RE = re.compile( r'^Test_[A-Za-z][A-Za-z0-9_]*$' )
   PRODUCTION_PREFIXES = (
      ( 'tests/api/', 'api' ),
      ( 'tests/tools/checks/', 'tools/checks' ),
      ( 'tests/tools/', 'tools' ),
   )
   ROOT = ProjectRoot.find()


   @classmethod
   def get_display_path( cls, path: Path ) -> str:
      try:
         return path.relative_to( cls.ROOT ).as_posix()

      except ValueError:
         return path.as_posix()


   @classmethod
   def load_config( cls ) -> dict[ str, Any ]:
      pyproject_path = cls.ROOT / 'pyproject.toml'

      if not pyproject_path.exists():
         return {}

      return (
         tomllib.loads( pyproject_path.read_text() )
         .get( 'tool', {} )
         .get( 'tzg_python_unit_tests', {} )
      )


   @classmethod
   def is_excluded_path( cls, path: Path, patterns: list[ str ] ) -> bool:
      display_path = cls.get_display_path( path )

      if any( part in { '.git', '__pycache__', 'node_modules' } for part in path.parts ):
         return True

      for pattern in patterns:
         if fnmatch( display_path, pattern ):
            return True

      return False


   @classmethod
   def production_prefix( cls, test_path: Path ) -> tuple[ str, str ] | None:
      display_path = cls.get_display_path( test_path )

      for test_prefix, production in cls.PRODUCTION_PREFIXES:
         if display_path.startswith( test_prefix ):
            return test_prefix, production

      return None


   @classmethod
   def expected_production_file( cls, test_path: Path ) -> Path:
      test_prefix, production = cls.production_prefix( test_path )
      stem = test_path.name[ : -len( '_tests.py' ) ]
      relative_parent = test_path.relative_to( cls.ROOT / test_prefix ).parent

      return cls.ROOT / production / relative_parent / f'{ stem }.py'


   @classmethod
   def has_parametrize_decorator( cls, node: ast.FunctionDef ) -> bool:
      for decorator in node.decorator_list:
         if isinstance( decorator, ast.Attribute ) and decorator.attr == 'parametrize':
            return True

         if (
               isinstance( decorator, ast.Call )
               and isinstance( decorator.func, ast.Attribute )
               and decorator.func.attr == 'parametrize' ):
            return True

      return False


   @classmethod
   def has_fixture_decorator( cls, node: ast.FunctionDef ) -> bool:
      for decorator in node.decorator_list:
         if isinstance( decorator, ast.Attribute ) and decorator.attr == 'fixture':
            return True

         if (
               isinstance( decorator, ast.Call )
               and isinstance( decorator.func, ast.Attribute )
               and decorator.func.attr == 'fixture' ):
            return True

      return False


   @classmethod
   def is_test_setup_definition( cls, node: ast.AST ) -> bool:
      if isinstance( node, ast.FunctionDef ):
         if node.name.startswith( 'Test_' ):
            return False

         if node.name.startswith( '_' ):
            return True

         return cls.has_fixture_decorator( node )

      if isinstance( node, ( ast.ClassDef, ast.Assign, ast.AnnAssign ) ):
         return True

      return False


   @classmethod
   def check_test_file_names( cls, test_paths: list[ Path ] ) -> list[ str ]:
      violations: list[ str ] = []
      production_to_tests: dict[ str, list[ str ] ] = {}

      for test_path in test_paths:
         display_path = cls.get_display_path( test_path )

         if cls.production_prefix( test_path ) == None:
            continue

         if test_path.name in ( 'conftest.py', '__init__.py' ):
            continue

         if not test_path.name.endswith( '_tests.py' ):
            violations.append(
               f'{ display_path }: test files must end with _tests.py' )
            continue

         production_file = cls.expected_production_file( test_path )
         production_display_path = cls.get_display_path( production_file )

         if not production_file.exists():
            violations.append(
               f'{ display_path }: expected production file '
               f'{ production_display_path }' )
            continue

         production_to_tests.setdefault(
            production_display_path,
            [] ).append( display_path )

      for production_display_path, test_display_paths in production_to_tests.items():
         if len( test_display_paths ) > 1:
            violations.append(
               f'{ production_display_path }: multiple test files found: '
               f'{ ", ".join( sorted( test_display_paths ) ) }' )

      return violations


   @classmethod
   def check_test_function_names( cls, test_path: Path ) -> list[ str ]:
      display_path = cls.get_display_path( test_path )
      violations: list[ str ] = []

      try:
         tree = ast.parse( test_path.read_text() )
      except SyntaxError as error:
         return [ f'{ display_path }: { error }' ]

      for node in tree.body:
         if not isinstance( node, ast.FunctionDef ) or not node.name.startswith( 'Test_' ):
            continue

         if cls.FULL_TEST_NAME_RE.match( node.name ):
            continue

         if (
               cls.has_parametrize_decorator( node )
               and cls.PARAMETRIZED_TEST_NAME_RE.match( node.name ) ):
            continue

         violations.append(
            f'{ display_path }:{ node.lineno }: { node.name } must match '
            'Test_[Method]_Test[Scenario]_Expect[Outcome] '
            '(parametrized tests may use Test_[Method] only)' )

      return violations


   @classmethod
   def test_definition_start_line( cls, node: ast.FunctionDef ) -> int:
      if node.decorator_list:
         return min( decorator.lineno for decorator in node.decorator_list )

      return node.lineno


   @classmethod
   def check_test_spacing( cls, test_path: Path ) -> list[ str ]:
      display_path = cls.get_display_path( test_path )

      try:
         file_text = test_path.read_text()
         tree = ast.parse( file_text )
      except SyntaxError as error:
         return [ f'{ display_path }: { error }' ]

      lines = file_text.splitlines()
      tests = [
         node
         for node in tree.body
         if isinstance( node, ast.FunctionDef ) and node.name.startswith( 'Test_' )
      ]
      violations: list[ str ] = []

      for _previous, current in zip( tests, tests[ 1: ] ):
         current_start = cls.test_definition_start_line( current )
         blank_line_count = 0
         line_index = current_start - 2

         while line_index >= 0 and lines[ line_index ].strip() == '':
            blank_line_count += 1
            line_index -= 1

         if blank_line_count == 2:
            continue

         violations.append(
            f'{ display_path }:{ current_start }: expected 2 blank lines between tests, '
            f'found { blank_line_count }.' )

      return violations


   @classmethod
   def check_helper_grouping( cls, test_path: Path ) -> list[ str ]:
      display_path = cls.get_display_path( test_path )
      violations: list[ str ] = []

      try:
         tree = ast.parse( test_path.read_text() )
      except SyntaxError as error:
         return [ f'{ display_path }: { error }' ]

      seen_test = False

      for node in tree.body:
         if isinstance( node, ast.FunctionDef ) and node.name.startswith( 'Test_' ):
            seen_test = True
            continue

         if not seen_test:
            continue

         if isinstance( node, ast.FunctionDef ) and cls.is_test_setup_definition( node ):
            kind = 'fixture' if cls.has_fixture_decorator( node ) else 'helper'

            violations.append(
               f'{ display_path }:{ node.lineno }: { kind } { node.name } '
               'must appear before all Test_ functions' )

      return violations


   @classmethod
   def check_test_syntax( cls, test_path: Path, *, check_nested_definitions: bool ) -> list[ str ]:
      display_path = cls.get_display_path( test_path )

      try:
         tree = ast.parse( test_path.read_text() )
      except SyntaxError as error:
         return [ f'{ display_path }: { error }' ]

      violations = [
         f'{ display_path }:{ node.lineno }: test files must not use try blocks. '
         'Use pytest.raises for expected errors and fixtures or context managers for teardown.'
         for node in ast.walk( tree )
         if isinstance( node, ( ast.Try, ast.TryStar ) )
      ]

      if not check_nested_definitions:
         return violations

      def visit( node: ast.AST, test_name: str ) -> None:
         for child in ast.iter_child_nodes( node ):
            if isinstance( child, ast.ClassDef ):
               violations.append(
                  f'{ display_path }:{ child.lineno }: do not define class { child.name } '
                  f'inside { test_name }' )

               for member in child.body:
                  if isinstance( member, ( ast.FunctionDef, ast.AsyncFunctionDef ) ):
                     violations.append(
                        f'{ display_path }:{ member.lineno }: do not define method { member.name } '
                        f'inside { test_name }' )

            visit( child, test_name )

      for node in tree.body:
         if isinstance( node, ast.FunctionDef ) and node.name.startswith( 'Test_' ):
            visit( node, node.name )

      return violations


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
      violations: list[ str ] = []

      violations.extend( cls.check_test_file_names( test_paths ) )

      for path in test_paths:
         violations.extend( cls.check_test_function_names( path ) )
         violations.extend( cls.check_test_spacing( path ) )
         violations.extend( cls.check_helper_grouping( path ) )

      named_test_paths = set( test_paths )

      for path in cls.iter_test_files( [ 'tests/**/*.py' ] ):
         violations.extend( cls.check_test_syntax( path, check_nested_definitions=path in named_test_paths ) )

      if not violations:
         return 0

      for violation in violations:
         print( violation )

      print( f'\nFound { len( violations ) } unit-test style violation(s).' )
      return 1


if __name__ == '__main__':
   raise SystemExit( PythonUnitTestStyle.main() )
