from __future__ import annotations

from io import BytesIO
import tokenize

from tools.lint.class_header_end_line import ClassHeaderEndLine
from tools.lint.class_header_scan import ClassHeaderScan


class PythonClassHeaderEndLines():
   OPENING_BRACKETS = ( '(', '[', '{' )
   CLOSING_BRACKETS = ( ')', ']', '}' )


   @classmethod
   def source_tokens( cls, file_text: str ) -> list[ tokenize.TokenInfo ]:
      return [
         token
         for token in tokenize.tokenize( BytesIO( file_text.encode() ).readline )
         if token.type != tokenize.ENDMARKER
      ]


   @classmethod
   def is_class_keyword( cls, token: tokenize.TokenInfo ) -> bool:
      return token.type == tokenize.NAME and token.string == 'class'


   @classmethod
   def find_header_end_line(
         cls,
         tokens: list[ tokenize.TokenInfo ],
         start_index: int ) -> ClassHeaderScan:
      depth = 0
      index = start_index

      while index < len( tokens ):
         token = tokens[ index ]
         index += 1

         if token.type != tokenize.OP:
            continue

         if token.string in cls.OPENING_BRACKETS:
            depth += 1
         elif token.string in cls.CLOSING_BRACKETS:
            depth -= 1
         elif token.string == ':' and depth == 0:
            return ClassHeaderScan( index, token.end[ 0 ] )

      return ClassHeaderScan( index, 0 )


   @classmethod
   def get_header_end_lines( cls, file_text: str ) -> list[ ClassHeaderEndLine ]:
      tokens = cls.source_tokens( file_text )
      header_end_lines: list[ ClassHeaderEndLine ] = []
      index = 0

      while index < len( tokens ):
         token = tokens[ index ]
         index += 1

         if not cls.is_class_keyword( token ):
            continue

         scan = cls.find_header_end_line( tokens, index )
         index = scan.next_index

         if scan.header_end_line == 0:
            continue

         header_end_lines.append( ClassHeaderEndLine(
            token.start[ 0 ],
            scan.header_end_line ) )

      return header_end_lines


   @classmethod
   def header_end_line_for(
         cls,
         header_end_lines: list[ ClassHeaderEndLine ],
         class_line: int ) -> int:
      for header in header_end_lines:
         if header.class_line == class_line:
            return header.header_end_line

      return 0
