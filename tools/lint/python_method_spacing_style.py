from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter


class PythonMethodSpacingStyle():


   @classmethod
   def get_definition_start_line( cls, node: ast.AST ) -> int:
      if getattr( node, 'decorator_list', None ):
         return min( decorator.lineno for decorator in node.decorator_list )

      return node.lineno


   @classmethod
   def check_file(
         cls,
         path: Path,
         file_text: str,
         tree: ast.AST,
         blank_lines_between_methods: int ) -> list[ HouseStyleViolation ]:
      lines = file_text.splitlines()
      violations: list[ HouseStyleViolation ] = []

      for node in ast.walk( tree ):
         if not isinstance( node, ast.ClassDef ):
            continue

         methods = [
            item
            for item in node.body
            if isinstance( item, ( ast.FunctionDef, ast.AsyncFunctionDef ) )
         ]

         for previous, current in zip( methods, methods[ 1: ] ):
            previous_end_line = previous.end_lineno or previous.lineno
            current_start_line = cls.get_definition_start_line( current )
            blank_line_count = cls.count_blank_lines(
               lines,
               previous_end_line + 1,
               current_start_line )

            if blank_line_count == blank_lines_between_methods:
               continue

            HouseStyleViolationReporter.add_violation(
               violations,
               path,
               current_start_line,
               1,
               AppStringProvider.format(
                  'lint.messages.methodSpacing',
                  expected=blank_lines_between_methods,
                  found=blank_line_count )
            )

      return violations


   @classmethod
   def count_blank_lines(
         cls,
         lines: list[ str ],
         start_line: int,
         end_line: int ) -> int:
      blank_line_count = 0

      for line_number in range( start_line, end_line ):
         if lines[ line_number - 1 ].strip() == '':
            blank_line_count += 1

      return blank_line_count
