from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_unit_test_decorators import PythonUnitTestDecorators


class PythonUnitTestHelperGroupingStyle():
   TEST_NAME_PREFIX = 'Test_'
   PRIVATE_NAME_PREFIX = '_'
   FIXTURE_DECORATOR = 'fixture'


   @classmethod
   def is_test_setup_definition( cls, node: ast.AST ) -> bool:
      if isinstance( node, ast.FunctionDef ):
         if node.name.startswith( cls.TEST_NAME_PREFIX ):
            return False

         if node.name.startswith( cls.PRIVATE_NAME_PREFIX ):
            return True

         return PythonUnitTestDecorators.has_decorator( node, cls.FIXTURE_DECORATOR )

      if isinstance( node, ( ast.ClassDef, ast.Assign, ast.AnnAssign ) ):
         return True

      return False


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
            kind = 'fixture' if PythonUnitTestDecorators.has_decorator( node, cls.FIXTURE_DECORATOR ) else 'helper'

            violations.append( AppStringProvider.format(
               'lint.messages.helperBeforeTests',
               path=display_path,
               line=node.lineno,
               kind=kind,
               name=node.name ) )

      return violations
