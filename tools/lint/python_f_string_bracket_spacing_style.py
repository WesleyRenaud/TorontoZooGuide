from __future__ import annotations

from pathlib import Path
import tokenize

from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_bracket_character_spacing_style import PythonBracketCharacterSpacingStyle
from tools.lint.python_bracket_pair import PythonBracketPair
from tools.lint.python_f_string_literal import PythonFStringLiteral
from tools.lint.python_source_character_positions import PythonSourceCharacterPositions
from tools.lint.source_position import SourcePosition


class PythonFStringBracketSpacingStyle():
   @classmethod
   def closing_bracket_matches_stack( cls, stack: list[ str ], character: str ) -> bool:
      if not stack:
         return False

      return stack[ -1 ] == PythonBracketPair.CLOSERS[ character ]


   @classmethod
   def check_f_string_field(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         positions: list[ SourcePosition ],
         text: str,
         start_index: int ) -> int:
      stack = [ '{' ]
      index = start_index

      while index < len( text ):
         character = text[ index ]

         if character in PythonFStringLiteral.QUOTE_CHARACTERS:
            index = PythonFStringLiteral.skip_string_literal( text, index )
            continue

         if character in PythonBracketPair.OPENERS:
            PythonBracketCharacterSpacingStyle.check_opening_spacing(
               violations,
               path,
               positions,
               text,
               index )
            stack.append( character )
            index += 1
            continue

         if character in PythonBracketPair.CLOSERS:
            PythonBracketCharacterSpacingStyle.check_closing_spacing(
               violations,
               path,
               positions,
               text,
               index )

            if cls.closing_bracket_matches_stack( stack, character ):
               stack.pop()
               index += 1

               if not stack:
                  return index

               continue

         index += 1

      return index


   @classmethod
   def check_f_string_token(
         cls,
         path: Path,
         token: tokenize.TokenInfo ) -> list[ HouseStyleViolation ]:
      if token.type != tokenize.STRING or not PythonFStringLiteral.is_f_string_token( token.string ):
         return []

      positions = PythonSourceCharacterPositions.build_char_positions(
         token.string,
         SourcePosition( token.start[ 0 ], token.start[ 1 ] ) )
      violations: list[ HouseStyleViolation ] = []
      index = 0

      while index < len( token.string ):
         if token.string[ index ] != '{':
            index += 1
            continue

         if PythonFStringLiteral.starts_escaped_brace( token.string, index ):
            index += 2
            continue

         PythonBracketCharacterSpacingStyle.check_opening_spacing(
            violations,
            path,
            positions,
            token.string,
            index )
         index = cls.check_f_string_field(
            violations,
            path,
            positions,
            token.string,
            index + 1 )

      return violations
