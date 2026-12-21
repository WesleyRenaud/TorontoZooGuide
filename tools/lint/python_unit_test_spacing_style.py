from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_method_spacing_style import PythonMethodSpacingStyle


class PythonUnitTestSpacingStyle():
   TEST_NAME_PREFIX = 'Test_'
   BLANK_LINES_BETWEEN_TESTS = 2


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
         current_start = PythonMethodSpacingStyle.get_definition_start_line( current )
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
