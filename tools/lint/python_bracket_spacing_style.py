from __future__ import annotations

from io import BytesIO
from pathlib import Path
import tokenize

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.source_position import SourcePosition


class PythonBracketSpacingStyle():
   SKIP_TOKEN_TYPES = {
      tokenize.NL,
      tokenize.NEWLINE,
      tokenize.INDENT,
      tokenize.DEDENT,
      tokenize.COMMENT,
      tokenize.ENCODING
   }
   OPENERS = {
      '(': ')',
      '[': ']',
      '{': '}'
   }
   CLOSERS = {
      ')': '(',
      ']': '[',
      '}': '{'
   }


   @classmethod
   def get_significant_token(
         cls,
         tokens: list[ tokenize.TokenInfo ],
         start_index: int,
         step: int ) -> tokenize.TokenInfo | None:
      index = start_index

      while 0 <= index < len( tokens ):
         token = tokens[ index ]

         if token.type not in cls.SKIP_TOKEN_TYPES:
            return token

         index += step

      return None


   @classmethod
   def build_char_positions(
         cls,
         text: str,
         start: SourcePosition ) -> list[ SourcePosition ]:
      line, column = start
      positions: list[ SourcePosition ] = []

      for character in text:
         positions.append( SourcePosition( line, column ) )

         if character == '\n':
            line += 1
            column = 0

         else:
            column += 1

      return positions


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

      if next_character == cls.OPENERS[ text[ index ] ] or next_character.isspace():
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

      if previous_character == cls.CLOSERS[ text[ index ] ] or previous_character.isspace():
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


   @classmethod
   def skip_string_literal( cls, text: str, index: int ) -> int:
      quote_character = text[ index ]
      is_triple_quoted = text[ index:index + 3 ] == quote_character * 3

      if is_triple_quoted:
         index += 3

         while index < len( text ):
            if text[ index ] == '\\':
               index += 2
               continue

            if text[ index:index + 3 ] == quote_character * 3:
               return index + 3

            index += 1

         return len( text )

      index += 1

      while index < len( text ):
         if text[ index ] == '\\':
            index += 2
            continue

         if text[ index ] == quote_character:
            return index + 1

         index += 1

      return len( text )


   @classmethod
   def is_f_string_token( cls, token_string: str ) -> bool:
      prefix = []
      index = 0

      while index < len( token_string ) and token_string[ index ].isalpha():
         prefix.append( token_string[ index ] )
         index += 1

      return 'f' in ''.join( prefix ).lower()


   @classmethod
   def closing_bracket_matches_stack( cls, stack: list[ str ], character: str ) -> bool:
      if not stack:
         return False

      return stack[ -1 ] == cls.CLOSERS[ character ]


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

         if character in { "'", '"' }:
            index = cls.skip_string_literal( text, index )
            continue

         if character in cls.OPENERS:
            cls.check_opening_spacing( violations, path, positions, text, index )
            stack.append( character )
            index += 1
            continue

         if character in cls.CLOSERS:
            cls.check_closing_spacing( violations, path, positions, text, index )

            if cls.closing_bracket_matches_stack( stack, character ):
               stack.pop()
               index += 1

               if not stack:
                  return index

               continue

         index += 1

      return index


   @classmethod
   def starts_escaped_brace( cls, text: str, index: int ) -> bool:
      if index + 1 >= len( text ):
         return False

      return text[ index + 1 ] == '{'


   @classmethod
   def check_f_string_token(
         cls,
         path: Path,
         token: tokenize.TokenInfo ) -> list[ HouseStyleViolation ]:
      if token.type != tokenize.STRING or not cls.is_f_string_token( token.string ):
         return []

      positions = cls.build_char_positions(
         token.string,
         SourcePosition( token.start[ 0 ], token.start[ 1 ] ) )
      violations: list[ HouseStyleViolation ] = []
      index = 0

      while index < len( token.string ):
         if token.string[ index ] != '{':
            index += 1
            continue

         if cls.starts_escaped_brace( token.string, index ):
            index += 2
            continue

         cls.check_opening_spacing( violations, path, positions, token.string, index )
         index = cls.check_f_string_field( violations, path, positions, token.string, index + 1 )

      return violations


   @classmethod
   def report_missing_space_after_opener(
         cls,
         violations: list[ HouseStyleViolation ],
         path: Path,
         tokens: list[ tokenize.TokenInfo ],
         index: int ) -> None:
      token = tokens[ index ]
      next_token = cls.get_significant_token( tokens, index + 1, 1 )

      if next_token == None:
         return

      if next_token.type == tokenize.OP and next_token.string == cls.OPENERS[ token.string ]:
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
      previous_token = cls.get_significant_token( tokens, index - 1, -1 )

      if previous_token == None:
         return

      if previous_token.type == tokenize.OP and previous_token.string == cls.CLOSERS[ token.string ]:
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

      if token.string in cls.OPENERS:
         cls.report_missing_space_after_opener( violations, path, tokens, index )
         return

      if token.string in cls.CLOSERS:
         cls.report_missing_space_before_closer( violations, path, tokens, index )


   @classmethod
   def check_file(
         cls,
         path: Path,
         file_text: str ) -> list[ HouseStyleViolation ]:
      tokens = [
         token
         for token in tokenize.tokenize( BytesIO( file_text.encode() ).readline )
         if token.type != tokenize.ENDMARKER
      ]
      violations: list[ HouseStyleViolation ] = []

      for index, token in enumerate( tokens ):
         if token.type == tokenize.STRING:
            violations.extend( cls.check_f_string_token( path, token ) )
            continue

         if token.type != tokenize.OP:
            continue

         cls.check_operator_token( violations, path, tokens, index )

      return violations
