from __future__ import annotations

import ast
from pathlib import Path
import re

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter


class PythonUnitTestLayoutStyle():
   FULL_TEST_NAME_RE = re.compile( AppStringProvider.values()[ 'lint.fullTestName' ] )
   PARAMETRIZED_TEST_NAME_RE = re.compile( AppStringProvider.values()[ 'lint.shortTestName' ] )
   TEST_NAME_PREFIX = 'Test_'
   PRIVATE_NAME_PREFIX = '_'
   PARAMETRIZE_DECORATOR = 'parametrize'
   FIXTURE_DECORATOR = 'fixture'
   BLANK_LINES_BETWEEN_TESTS = 2


   @classmethod
   def has_decorator( cls, node: ast.FunctionDef, decorator_name: str ) -> bool:
      for decorator in node.decorator_list:
         if isinstance( decorator, ast.Attribute ) and decorator.attr == decorator_name:
            return True

         if (
               isinstance( decorator, ast.Call )
               and isinstance( decorator.func, ast.Attribute )
               and decorator.func.attr == decorator_name ):
            return True

      return False


   @classmethod
   def has_parametrize_decorator( cls, node: ast.FunctionDef ) -> bool:
      return cls.has_decorator( node, cls.PARAMETRIZE_DECORATOR )


   @classmethod
   def has_fixture_decorator( cls, node: ast.FunctionDef ) -> bool:
      return cls.has_decorator( node, cls.FIXTURE_DECORATOR )


   @classmethod
   def is_test_setup_definition( cls, node: ast.AST ) -> bool:
      if isinstance( node, ast.FunctionDef ):
         if node.name.startswith( cls.TEST_NAME_PREFIX ):
            return False

         if node.name.startswith( cls.PRIVATE_NAME_PREFIX ):
            return True

         return cls.has_fixture_decorator( node )

      if isinstance( node, ( ast.ClassDef, ast.Assign, ast.AnnAssign ) ):
         return True

      return False


   @classmethod
   def check_test_function_names( cls, test_path: Path, tree: ast.AST ) -> list[ str ]:
      display_path = HouseStyleViolationReporter.get_display_path( test_path )
      violations: list[ str ] = []

      for node in tree.body:
         if not isinstance( node, ast.FunctionDef ) or not node.name.startswith( cls.TEST_NAME_PREFIX ):
            continue

         if cls.FULL_TEST_NAME_RE.match( node.name ):
            continue

         if (
               cls.has_parametrize_decorator( node )
               and cls.PARAMETRIZED_TEST_NAME_RE.match( node.name ) ):
            continue

         violations.append( AppStringProvider.format(
            'lint.messages.pythonTestName',
            path=display_path,
            line=node.lineno,
            name=node.name ) )

      return violations


   @classmethod
   def test_definition_start_line( cls, node: ast.FunctionDef ) -> int:
      if node.decorator_list:
         return min( decorator.lineno for decorator in node.decorator_list )

      return node.lineno


   @classmethod
   def check_test_spacing( cls, test_path: Path, file_text: str, tree: ast.AST ) -> list[ str ]:
      display_path = HouseStyleViolationReporter.get_display_path( test_path )
      lines = file_text.splitlines()
      tests = [
         node
         for node in tree.body
         if isinstance( node, ast.FunctionDef ) and node.name.startswith( cls.TEST_NAME_PREFIX )
      ]
      violations: list[ str ] = []

      for _previous, current in zip( tests, tests[ 1: ] ):
         current_start = cls.test_definition_start_line( current )
         blank_line_count = 0
         line_index = current_start - 2

         while line_index >= 0 and lines[ line_index ].strip() == '':
            blank_line_count += 1
            line_index -= 1

         if blank_line_count == cls.BLANK_LINES_BETWEEN_TESTS:
            continue

         violations.append( AppStringProvider.format(
            'lint.messages.blankLinesBetweenTests',
            path=display_path,
            line=current_start,
            count=blank_line_count ) )

      return violations


   @classmethod
   def check_helper_grouping( cls, test_path: Path, tree: ast.AST ) -> list[ str ]:
      display_path = HouseStyleViolationReporter.get_display_path( test_path )
      violations: list[ str ] = []
      seen_test = False

      for node in tree.body:
         if isinstance( node, ast.FunctionDef ) and node.name.startswith( cls.TEST_NAME_PREFIX ):
            seen_test = True
            continue

         if not seen_test:
            continue

         if isinstance( node, ast.FunctionDef ) and cls.is_test_setup_definition( node ):
            kind = 'fixture' if cls.has_fixture_decorator( node ) else 'helper'

            violations.append( AppStringProvider.format(
               'lint.messages.helperBeforeTests',
               path=display_path,
               line=node.lineno,
               kind=kind,
               name=node.name ) )

      return violations
