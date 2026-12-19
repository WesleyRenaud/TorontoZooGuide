from __future__ import annotations

from pathlib import Path
import tokenize

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_bracket_pair import PythonBracketPair
from tools.lint.python_significant_token import PythonSignificantToken


class PythonBracketTokenSpacingStyle():
   @classmethod
   def report_missing_space_after_opener(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         tokens: list[ tokenize.TokenInfo ],
         index: int ) -> None:
      token = tokens[ index ]
      next_token = PythonSignificantToken.get_significant_token( tokens, index + 1, 1 )

      if next_token == None:
         return

      if next_token.type == tokenize.OP and next_token.string == PythonBracketPair.OPENERS[ token.string ]:
         return

      if next_token.start[ 0 ] != token.end[ 0 ] or next_token.start[ 1 ] != token.end[ 1 ]:
         return

      HouseStyleViolationReporter.add_violation(
         violations,
         path,
         token.start[ 0 ],
         token.start[ 1 ] + 1,
         AppStringProvider.format(
            'lint.messages.missingSpaceAfter',
            token=token.string )
      )


   @classmethod
   def report_missing_space_before_closer(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         tokens: list[ tokenize.TokenInfo ],
         index: int ) -> None:
      token = tokens[ index ]
      previous_token = PythonSignificantToken.get_significant_token( tokens, index - 1, -1 )

      if previous_token == None:
         return

      if previous_token.type == tokenize.OP and previous_token.string == PythonBracketPair.CLOSERS[ token.string ]:
         return

      if previous_token.end[ 0 ] != token.start[ 0 ] or previous_token.end[ 1 ] != token.start[ 1 ]:
         return

      HouseStyleViolationReporter.add_violation(
         violations,
         path,
         token.start[ 0 ],
         token.start[ 1 ] + 1,
         AppStringProvider.format(
            'lint.messages.missingSpaceBefore',
            token=token.string )
      )


   @classmethod
   def check_operator_token(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         tokens: list[ tokenize.TokenInfo ],
         index: int ) -> None:
      token = tokens[ index ]

      if token.string in PythonBracketPair.OPENERS:
         cls.report_missing_space_after_opener( violations, path, tokens, index )
         return

      if token.string in PythonBracketPair.CLOSERS:
         cls.report_missing_space_before_closer( violations, path, tokens, index )
