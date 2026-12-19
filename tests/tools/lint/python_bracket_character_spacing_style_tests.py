from __future__ import annotations

from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_bracket_character_spacing_style import PythonBracketCharacterSpacingStyle
from tools.lint.python_source_character_positions import PythonSourceCharacterPositions
from tools.lint.source_position import SourcePosition

FILE_NAME = 'sample.py'


def _opening(
      tmp_path: Path,
      text: str,
      index: int ) -> list[ HouseStyleViolation ]:
   violations: list[ HouseStyleViolation ] = []
   positions = PythonSourceCharacterPositions.build_char_positions( text, SourcePosition( 3, 2 ) )

   PythonBracketCharacterSpacingStyle.check_opening_spacing(
      violations,
      tmp_path / FILE_NAME,
      positions,
      text,
      index )

   return violations


def _closing(
      tmp_path: Path,
      text: str,
      index: int ) -> list[ HouseStyleViolation ]:
   violations: list[ HouseStyleViolation ] = []
   positions = PythonSourceCharacterPositions.build_char_positions( text, SourcePosition( 3, 2 ) )

   PythonBracketCharacterSpacingStyle.check_closing_spacing(
      violations,
      tmp_path / FILE_NAME,
      positions,
      text,
      index )

   return violations


def _violation(
      tmp_path: Path,
      column: int,
      message: str ) -> HouseStyleViolation:
   return HouseStyleViolation(
      ( tmp_path / FILE_NAME ).as_posix(),
      3,
      column,
      message )


def Test_CheckOpeningSpacing_TestTightContent_ExpectMissingSpaceAfter( tmp_path: Path ) -> None:
   assert _opening( tmp_path, '{(a)}', 0 ) == [
      _violation(
         tmp_path,
         3,
         AppStringProvider.format( 'lint.messages.missingSpaceAfter', token='{' ) ),
   ]


def Test_CheckOpeningSpacing_TestSpacedContent_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _opening( tmp_path, '{ a }', 0 ) == []


def Test_CheckOpeningSpacing_TestMatchingCloser_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _opening( tmp_path, '()', 0 ) == []


def Test_CheckOpeningSpacing_TestOpenerAtEnd_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _opening( tmp_path, '{', 0 ) == []


def Test_CheckClosingSpacing_TestTightContent_ExpectMissingSpaceBefore( tmp_path: Path ) -> None:
   assert _closing( tmp_path, '{(a)}', 4 ) == [
      _violation(
         tmp_path,
         7,
         AppStringProvider.format( 'lint.messages.missingSpaceBefore', token='}' ) ),
   ]


def Test_CheckClosingSpacing_TestSpacedContent_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _closing( tmp_path, '( a )', 4 ) == []


def Test_CheckClosingSpacing_TestMatchingOpener_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _closing( tmp_path, '[]', 1 ) == []


def Test_CheckClosingSpacing_TestCloserAtStart_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _closing( tmp_path, ')', 0 ) == []
