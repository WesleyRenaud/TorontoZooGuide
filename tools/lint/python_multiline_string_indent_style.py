from __future__ import annotations

from io import StringIO
from pathlib import Path
import tokenize

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter


class PythonMultilineStringIndentStyle():
   @classmethod
   def get_indentation( cls, line: str ) -> int:
      return len( line ) - len( line.lstrip() )


   @classmethod
   def check_string(
         cls,
         path: Path,
         lines: list[ str ],
         start_line: int,
         end_line: int,
         violations: list[ HouseStyleViolation ] ) -> None:
      if end_line == start_line:
         return

      opening_indentation = cls.get_indentation( lines[ start_line - 1 ] )

      for line_number in range( start_line + 1, end_line + 1 ):
         line = lines[ line_number - 1 ]

         if line.strip() == '':
            continue

         indentation = cls.get_indentation( line )

         if indentation >= opening_indentation:
            continue

         HouseStyleViolationReporter.add_violation(
            violations,
            path,
            line_number,
            indentation + 1,
            AppStringProvider.format(
               'lint.messages.multilineStringIndent',
               expected=opening_indentation,
               found=indentation )
         )


   @classmethod
   def check_file(
         cls,
         path: Path,
         file_text: str ) -> list[ HouseStyleViolation ]:
      lines = file_text.splitlines()
      violations: list[ HouseStyleViolation ] = []
      f_string_start_lines: list[ int ] = []

      for token in tokenize.generate_tokens( StringIO( file_text ).readline ):
         if token.type == tokenize.STRING:
            cls.check_string(
               path,
               lines,
               token.start[ 0 ],
               token.end[ 0 ],
               violations )

         elif token.type == getattr( tokenize, 'FSTRING_START', None ):
            f_string_start_lines.append( token.start[ 0 ] )

         elif token.type == getattr( tokenize, 'FSTRING_END', None ):
            cls.check_string(
               path,
               lines,
               f_string_start_lines.pop(),
               token.end[ 0 ],
               violations )

      return violations
