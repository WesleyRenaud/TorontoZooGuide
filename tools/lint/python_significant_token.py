from __future__ import annotations

import tokenize


class PythonSignificantToken():
   SKIP_TOKEN_TYPES = {
      tokenize.NL,
      tokenize.NEWLINE,
      tokenize.INDENT,
      tokenize.DEDENT,
      tokenize.COMMENT,
      tokenize.ENCODING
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
