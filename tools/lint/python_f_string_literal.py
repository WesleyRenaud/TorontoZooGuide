from __future__ import annotations


class PythonFStringLiteral():
   QUOTE_CHARACTERS = { "'", '"' }
   ESCAPE_CHARACTER = '\\'


   @classmethod
   def is_f_string_token( cls, token_string: str ) -> bool:
      prefix = []
      index = 0

      while index < len( token_string ) and token_string[ index ].isalpha():
         prefix.append( token_string[ index ] )
         index += 1

      return 'f' in ''.join( prefix ).lower()


   @classmethod
   def starts_escaped_brace( cls, text: str, index: int ) -> bool:
      if index + 1 >= len( text ):
         return False

      return text[ index + 1 ] == '{'


   @classmethod
   def find_closing_quote(
         cls,
         text: str,
         index: int,
         quote: str ) -> int:
      while index < len( text ):
         if text[ index ] == cls.ESCAPE_CHARACTER:
            index += 2
            continue

         if text.startswith( quote, index ):
            return index + len( quote )

         index += 1

      return len( text )


   @classmethod
   def skip_string_literal( cls, text: str, index: int ) -> int:
      quote_character = text[ index ]
      triple_quote = quote_character * 3

      if text.startswith( triple_quote, index ):
         return cls.find_closing_quote( text, index + 3, triple_quote )

      return cls.find_closing_quote( text, index + 1, quote_character )
