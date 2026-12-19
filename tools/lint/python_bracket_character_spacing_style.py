from __future__ import annotations

from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_bracket_pair import PythonBracketPair
from tools.lint.source_position import SourcePosition


class PythonBracketCharacterSpacingStyle():
   @classmethod
   def check_opening_spacing(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         positions: list[ SourcePosition ],
         text: str,
         index: int ) -> None:
      if index + 1 >= len( text ):
         return

      next_character = text[ index + 1 ]

      if next_character == PythonBracketPair.OPENERS[ text[ index ] ] or next_character.isspace():
         return

      line, column = positions[ index ]
      HouseStyleViolationReporter.add_violation(
         violations,
         path,
         line,
         column + 1,
         AppStringProvider.format(
            'lint.messages.missingSpaceAfter',
            token=text[ index ] )
      )


   @classmethod
   def check_closing_spacing(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         positions: list[ SourcePosition ],
         text: str,
         index: int ) -> None:
      if index == 0:
         return

      previous_character = text[ index - 1 ]

      if previous_character == PythonBracketPair.CLOSERS[ text[ index ] ] or previous_character.isspace():
         return

      line, column = positions[ index ]
      HouseStyleViolationReporter.add_violation(
         violations,
         path,
         line,
         column + 1,
         AppStringProvider.format(
            'lint.messages.missingSpaceBefore',
            token=text[ index ] )
      )
