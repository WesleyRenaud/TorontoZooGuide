from __future__ import annotations

from tools.lint.python_source_character_positions import PythonSourceCharacterPositions
from tools.lint.source_position import SourcePosition


def Test_BuildCharPositions_TestSingleLine_ExpectIncreasingColumns() -> None:
   positions = PythonSourceCharacterPositions.build_char_positions( 'abc', SourcePosition( 2, 4 ) )

   assert positions == [
      SourcePosition( 2, 4 ),
      SourcePosition( 2, 5 ),
      SourcePosition( 2, 6 ),
   ]


def Test_BuildCharPositions_TestNewline_ExpectNextLineAtColumnZero() -> None:
   positions = PythonSourceCharacterPositions.build_char_positions( 'a\nb', SourcePosition( 1, 0 ) )

   assert positions == [
      SourcePosition( 1, 0 ),
      SourcePosition( 1, 1 ),
      SourcePosition( 2, 0 ),
   ]


def Test_BuildCharPositions_TestEmptyText_ExpectNoPositions() -> None:
   assert PythonSourceCharacterPositions.build_char_positions( '', SourcePosition( 1, 0 ) ) == []
