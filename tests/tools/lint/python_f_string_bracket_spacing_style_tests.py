from __future__ import annotations

from pathlib import Path
import tokenize

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_f_string_bracket_spacing_style import PythonFStringBracketSpacingStyle
from tools.lint.python_source_character_positions import PythonSourceCharacterPositions
from tools.lint.source_position import SourcePosition

FILE_NAME = 'sample.py'


def _string_token(
      token_string: str,
      token_type: int,
      start_line: int,
      start_column: int ) -> tokenize.TokenInfo:
   start = ( start_line, start_column )
   return tokenize.TokenInfo( token_type, token_string, start, start, '' )


def _check_token(
      tmp_path: Path,
      token_string: str,
      token_type: int ) -> list[ HouseStyleViolation ]:
   return PythonFStringBracketSpacingStyle.check_f_string_token(
      tmp_path / FILE_NAME,
      _string_token( token_string, token_type, 1, 0 ) )


def _check_field(
      tmp_path: Path,
      text: str,
      start_index: int,
      violations: list[ HouseStyleViolation ] ) -> int:
   positions = PythonSourceCharacterPositions.build_char_positions( text, SourcePosition( 1, 0 ) )

   return PythonFStringBracketSpacingStyle.check_f_string_field(
      violations,
      tmp_path / FILE_NAME,
      positions,
      text,
      start_index )


def _violation(
      tmp_path: Path,
      line: int,
      column: int,
      message: str ) -> HouseStyleViolation:
   return HouseStyleViolation(
      ( tmp_path / FILE_NAME ).as_posix(),
      line,
      column,
      message )


def _after( token: str ) -> str:
   return AppStringProvider.format( 'lint.messages.missingSpaceAfter', token=token )


def _before( token: str ) -> str:
   return AppStringProvider.format( 'lint.messages.missingSpaceBefore', token=token )


def Test_ClosingBracketMatchesStack_TestEmptyStack_ExpectFalse() -> None:
   assert not PythonFStringBracketSpacingStyle.closing_bracket_matches_stack( [], '}' )


def Test_ClosingBracketMatchesStack_TestMatchingOpener_ExpectTrue() -> None:
   assert PythonFStringBracketSpacingStyle.closing_bracket_matches_stack( [ '{', '[' ], ']' )


def Test_ClosingBracketMatchesStack_TestDifferentOpener_ExpectFalse() -> None:
   assert not PythonFStringBracketSpacingStyle.closing_bracket_matches_stack( [ '{' ], ')' )


def Test_CheckFStringField_TestTightNestedBrackets_ExpectMissingSpaces( tmp_path: Path ) -> None:
   violations: list[ HouseStyleViolation ] = []

   end_index = _check_field( tmp_path, '{(a)}', 1, violations )

   assert end_index == 5
   assert violations == [
      _violation( tmp_path, 1, 2, _after( "(" ) ),
      _violation( tmp_path, 1, 4, _before( ")" ) ),
      _violation( tmp_path, 1, 5, _before( "}" ) ),
   ]


def Test_CheckFStringField_TestSpacedNestedBrackets_ExpectNoViolations( tmp_path: Path ) -> None:
   violations: list[ HouseStyleViolation ] = []

   end_index = _check_field( tmp_path, '{ ( a ) }', 1, violations )

   assert end_index == 9
   assert violations == []


def Test_CheckFStringField_TestBracketsInsideStringLiteral_ExpectNoViolations( tmp_path: Path ) -> None:
   violations: list[ HouseStyleViolation ] = []

   end_index = _check_field( tmp_path, "{ '(' }", 1, violations )

   assert end_index == 7
   assert violations == []


def Test_CheckFStringField_TestMismatchedCloser_ExpectMissingSpaceBefore( tmp_path: Path ) -> None:
   violations: list[ HouseStyleViolation ] = []

   end_index = _check_field( tmp_path, '{a)}', 1, violations )

   assert end_index == 4
   assert violations == [
      _violation( tmp_path, 1, 3, _before( ')' ) ),
      _violation( tmp_path, 1, 4, _before( '}' ) ),
   ]


def Test_CheckFStringField_TestUnterminatedField_ExpectEndOfText( tmp_path: Path ) -> None:
   violations: list[ HouseStyleViolation ] = []

   end_index = _check_field( tmp_path, '{(a)', 1, violations )

   assert end_index == 4
   assert violations == [
      _violation( tmp_path, 1, 2, _after( "(" ) ),
      _violation( tmp_path, 1, 4, _before( ")" ) ),
   ]


def Test_CheckFStringToken_TestNameToken_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check_token( tmp_path, 'f"{(a)}"', tokenize.NAME ) == []


def Test_CheckFStringToken_TestPlainString_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check_token( tmp_path, '"{(a)}"', tokenize.STRING ) == []


def Test_CheckFStringToken_TestTightField_ExpectMissingSpaces( tmp_path: Path ) -> None:
   assert _check_token( tmp_path, 'f"{(a)}"', tokenize.STRING ) == [
      _violation( tmp_path, 1, 3, _after( "{" ) ),
      _violation( tmp_path, 1, 4, _after( "(" ) ),
      _violation( tmp_path, 1, 6, _before( ")" ) ),
      _violation( tmp_path, 1, 7, _before( "}" ) ),
   ]


def Test_CheckFStringToken_TestEscapedBraces_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check_token( tmp_path, 'f"{{(a)}}"', tokenize.STRING ) == []


def Test_CheckFStringToken_TestBraceAtEndOfLiteral_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check_token( tmp_path, 'f"{{"', tokenize.STRING ) == []


def Test_CheckFStringToken_TestMultilineField_ExpectLineAndColumnFromToken( tmp_path: Path ) -> None:
   violations = PythonFStringBracketSpacingStyle.check_f_string_token(
      tmp_path / FILE_NAME,
      _string_token( 'f"""\n{(a)}\n"""', tokenize.STRING, 4, 2 ) )

   assert violations == [
      _violation( tmp_path, 5, 1, _after( '{' ) ),
      _violation( tmp_path, 5, 2, _after( '(' ) ),
      _violation( tmp_path, 5, 4, _before( ')' ) ),
      _violation( tmp_path, 5, 5, _before( '}' ) ),
   ]
