from __future__ import annotations

import ast
from pathlib import Path
import re

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_unit_test_decorators import PythonUnitTestDecorators


class PythonUnitTestNameStyle():
   FULL_TEST_NAME_RE = re.compile( AppStringProvider.values()[ 'lint.fullTestName' ] )
   PARAMETRIZED_TEST_NAME_RE = re.compile( AppStringProvider.values()[ 'lint.shortTestName' ] )
   TEST_NAME_PREFIX = 'Test_'
   PARAMETRIZE_DECORATOR = 'parametrize'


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
               PythonUnitTestDecorators.has_decorator( node, cls.PARAMETRIZE_DECORATOR )
               and cls.PARAMETRIZED_TEST_NAME_RE.match( node.name ) ):
            continue

         violations.append( AppStringProvider.format(
            'lint.messages.pythonTestName',
            path=display_path,
            line=node.lineno,
            name=node.name ) )

      return violations
