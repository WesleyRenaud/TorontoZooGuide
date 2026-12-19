from __future__ import annotations

from io import BytesIO
from pathlib import Path
import tokenize

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_bracket_token_spacing_style import PythonBracketTokenSpacingStyle

FILE_NAME = 'sample.py'


def _tokens( source: str ) -> list[ tokenize.TokenInfo ]:
   return [
      token
      for token in tokenize.tokenize( BytesIO( source.encode() ).readline )
      if token.type != tokenize.ENDMARKER
   ]


def _index_of( tokens: list[ tokenize.TokenInfo ], token_string: str ) -> int:
   return [ token.string for token in tokens ].index( token_string )


def _check(
      tmp_path: Path,
      source: str,
      token_string: str ) -> list[ HouseStyleViolation ]:
   tokens = _tokens( source )
   violations: list[ HouseStyleViolation ] = []

   PythonBracketTokenSpacingStyle.check_operator_token(
      violations,
      tmp_path / FILE_NAME,
      tokens,
      _index_of( tokens, token_string ) )

   return violations


def _violation(
      tmp_path: Path,
      column: int,
      message: str ) -> HouseStyleViolation:
   return HouseStyleViolation(
      ( tmp_path / FILE_NAME ).as_posix(),
      1,
      column,
      message )


def _after( token: str ) -> str:
   return AppStringProvider.format( 'lint.messages.missingSpaceAfter', token=token )


def _before( token: str ) -> str:
   return AppStringProvider.format( 'lint.messages.missingSpaceBefore', token=token )


def Test_CheckOperatorToken_TestTightOpener_ExpectMissingSpaceAfter( tmp_path: Path ) -> None:
   assert _check( tmp_path, 'x = (1 )\n', '(' ) == [
      _violation( tmp_path, 5, _after( '(' ) ),
   ]


def Test_CheckOperatorToken_TestTightSquareOpener_ExpectMissingSpaceAfter( tmp_path: Path ) -> None:
   assert _check( tmp_path, 'x = [1 ]\n', '[' ) == [
      _violation( tmp_path, 5, _after( '[' ) ),
   ]


def Test_CheckOperatorToken_TestSpacedOpener_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, 'x = ( 1 )\n', '(' ) == []


def Test_CheckOperatorToken_TestEmptyBrackets_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, 'x = {}\n', '{' ) == []


def Test_CheckOperatorToken_TestOpenerFollowedByNewline_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, 'x = (\n   1 )\n', '(' ) == []


def Test_CheckOperatorToken_TestOpenerFollowedByComment_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, 'x = (  # note\n   1 )\n', '(' ) == []


def Test_CheckOperatorToken_TestOpenerAsLastToken_ExpectNoViolations( tmp_path: Path ) -> None:
   tokens = _tokens( 'x = ( 1 )\n' )
   violations: list[ HouseStyleViolation ] = []

   PythonBracketTokenSpacingStyle.report_missing_space_after_opener(
      violations,
      tmp_path / FILE_NAME,
      tokens[ :_index_of( tokens, '(' ) + 1 ],
      _index_of( tokens, '(' ) )

   assert violations == []


def Test_CheckOperatorToken_TestTightCloser_ExpectMissingSpaceBefore( tmp_path: Path ) -> None:
   assert _check( tmp_path, 'x = ( 1)\n', ')' ) == [
      _violation( tmp_path, 8, _before( ')' ) ),
   ]


def Test_CheckOperatorToken_TestTightCurlyCloser_ExpectMissingSpaceBefore( tmp_path: Path ) -> None:
   assert _check( tmp_path, 'x = { 1: 2}\n', '}' ) == [
      _violation( tmp_path, 11, _before( "}" ) ),
   ]


def Test_CheckOperatorToken_TestSpacedCloser_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, 'x = [ 1 ]\n', ']' ) == []


def Test_CheckOperatorToken_TestEmptyCloser_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, 'x = ()\n', ')' ) == []


def Test_CheckOperatorToken_TestCloserOnNextLine_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, 'x = ( 1\n)\n', ')' ) == []


def Test_CheckOperatorToken_TestCloserAtStartOfTokens_ExpectNoViolations( tmp_path: Path ) -> None:
   tokens = [ tokenize.TokenInfo( tokenize.OP, ')', ( 1, 0 ), ( 1, 1 ), ')' ) ]
   violations: list[ HouseStyleViolation ] = []

   PythonBracketTokenSpacingStyle.check_operator_token(
      violations,
      tmp_path / FILE_NAME,
      tokens,
      0 )

   assert violations == []


def Test_CheckOperatorToken_TestNonBracketOperator_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, 'x = 1\n', '=' ) == []
