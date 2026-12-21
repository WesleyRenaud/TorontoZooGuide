from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.class_header_end_line import ClassHeaderEndLine
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_blank_lines import PythonBlankLines
from tools.lint.python_class_header_end_lines import PythonClassHeaderEndLines
from tools.lint.python_definition_start_line import PythonDefinitionStartLine


class PythonClassHeaderSpacingStyle():
   @classmethod
   def has_blank_line_gap_after_header(
         cls,
         node: ast.ClassDef,
         header_end_line: int ) -> bool:
      if not node.body or header_end_line == 0:
         return False

      return PythonDefinitionStartLine.get_start_line( node.body[ 0 ] ) > header_end_line


   @classmethod
   def check_class(
         cls,
         path: Path,
         lines: list[ str ],
         node: ast.ClassDef,
         header_end_lines: list[ ClassHeaderEndLine ],
         violations: list[ HouseStyleViolation ] ) -> None:
      header_end_line = PythonClassHeaderEndLines.header_end_line_for(
         header_end_lines,
         node.lineno )

      if not cls.has_blank_line_gap_after_header( node, header_end_line ):
         return

      blank_line_count = PythonBlankLines.count_blank_lines_after(
         lines,
         header_end_line )

      if blank_line_count == 0:
         return

      HouseStyleViolationReporter.add_violation(
         violations,
         path,
         header_end_line,
         1,
         AppStringProvider.format(
            'lint.messages.classHeaderSpacing',
            found=blank_line_count )
      )
