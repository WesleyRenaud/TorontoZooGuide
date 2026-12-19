from __future__ import annotations

from tools.lint.source_position import SourcePosition


class PythonSourceCharacterPositions():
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
