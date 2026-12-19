from __future__ import annotations

import ast
from io import BytesIO
from pathlib import Path
import tokenize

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
      class_header_end_lines = cls.get_class_header_end_lines( file_text )

      for node in ast.walk( tree ):
         if not isinstance( node, ast.ClassDef ):
            continue

         header_end_line = class_header_end_lines[ node.lineno ]
         if cls.get_definition_start_line( node.body[ 0 ] ) > header_end_line:
            cls.check_class_header_spacing(
               path,
               lines,
               header_end_line,
               violations )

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
   def get_class_header_end_lines( cls, file_text: str ) -> dict[ int, int ]:
      tokens = [
         token
         for token in tokenize.tokenize( BytesIO( file_text.encode() ).readline )
         if token.type != tokenize.ENDMARKER
      ]
      header_end_lines: dict[ int, int ] = {}
      index = 0

      while index < len( tokens ):
         token = tokens[ index ]
         index += 1

         if token.type != tokenize.NAME or token.string != 'class':
            continue

         depth = 0

         while index < len( tokens ):
            current = tokens[ index ]
            index += 1

            if current.type != tokenize.OP:
               continue

            if current.string in ( '(', '[', '{' ):
               depth += 1
            elif current.string in ( ')', ']', '}' ):
               depth -= 1
            elif current.string == ':' and depth == 0:
               header_end_lines[ token.start[ 0 ] ] = current.end[ 0 ]
               break

      return header_end_lines


   @classmethod
   def check_class_header_spacing(
         cls,
         path: Path,
         lines: list[ str ],
         header_end_line: int,
         violations: list[ HouseStyleViolation ] ) -> None:
      next_line = header_end_line + 1

      while next_line <= len( lines ) and lines[ next_line - 1 ].strip() == '':
         next_line += 1

      blank_line_count = next_line - header_end_line - 1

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
