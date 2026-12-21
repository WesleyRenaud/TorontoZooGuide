from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_blank_lines import PythonBlankLines
from tools.lint.python_class_header_end_lines import PythonClassHeaderEndLines
from tools.lint.python_class_header_spacing_style import PythonClassHeaderSpacingStyle
from tools.lint.python_definition_start_line import PythonDefinitionStartLine


class PythonMethodSpacingStyle():
   @classmethod
   def class_methods(
         cls,
         node: ast.ClassDef ) -> list[ ast.FunctionDef | ast.AsyncFunctionDef ]:
      return [
         item
         for item in node.body
         if isinstance( item, ( ast.FunctionDef, ast.AsyncFunctionDef ) )
      ]


   @classmethod
   def check_method_spacing(
         cls,
         path: Path,
         lines: list[ str ],
         methods: list[ ast.FunctionDef | ast.AsyncFunctionDef ],
         blank_lines_between_methods: int,
         violations: list[ HouseStyleViolation ] ) -> None:
      for previous, current in zip( methods, methods[ 1: ] ):
         previous_end_line = previous.end_lineno or previous.lineno
         current_start_line = PythonDefinitionStartLine.get_start_line( current )
         blank_line_count = PythonBlankLines.count_blank_lines(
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


   @classmethod
   def check_file(
         cls,
         path: Path,
         file_text: str,
         tree: ast.AST,
         blank_lines_between_methods: int ) -> list[ HouseStyleViolation ]:
      lines = file_text.splitlines()
      violations: list[ HouseStyleViolation ] = []
      header_end_lines = PythonClassHeaderEndLines.get_header_end_lines( file_text )

      for node in ast.walk( tree ):
         if not isinstance( node, ast.ClassDef ):
            continue

         PythonClassHeaderSpacingStyle.check_class(
            path,
            lines,
            node,
            header_end_lines,
            violations )
         cls.check_method_spacing(
            path,
            lines,
            cls.class_methods( node ),
            blank_lines_between_methods,
            violations )

      return violations
