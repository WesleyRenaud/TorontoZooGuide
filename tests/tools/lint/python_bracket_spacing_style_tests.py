from __future__ import annotations

from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_bracket_spacing_style import PythonBracketSpacingStyle

FILE_NAME = 'sample.py'
TIGHT_PARENTHESES = 'x = (1)\n'
SPACED_BRACKETS = 'x = ( 1 )\ny = [ 2 ]\nz = { 3: 4 }\nempty = ()\nnested = ( ( 1 ) )\n'
TIGHT_F_STRING = 'x = f"{(a)}"\n'
SPACED_F_STRING = 'x = f"{ ( a ) }"\ny = f"{{}}"\nz = f\'{ ( b ) }\'\n'
MULTILINE_LIST = 'values = [\n   1,\n]\n'


def _check( tmp_path: Path, source: str ) -> list[ HouseStyleViolation ]:
   path = tmp_path / FILE_NAME
   path.write_text( source )
   return PythonBracketSpacingStyle.check_file( path, source )


def _missing_space_after( token: str ) -> str:
   return AppStringProvider.format(
      'lint.messages.missingSpaceAfter',
      token=token )


def _missing_space_before( token: str ) -> str:
   return AppStringProvider.format(
      'lint.messages.missingSpaceBefore',
      token=token )


def Test_CheckFile_TestTightParentheses_ExpectMissingSpaces( tmp_path: Path ) -> None:
   violations = _check( tmp_path, TIGHT_PARENTHESES )

   assert [ ( v.line, v.column, v.message ) for v in violations ] == [
      ( 1, 5, _missing_space_after( '(' ) ),
      ( 1, 7, _missing_space_before( ')' ) ),
   ]


def Test_CheckFile_TestSpacedAndEmptyBrackets_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, SPACED_BRACKETS ) == []


def Test_CheckFile_TestMultilineList_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, MULTILINE_LIST ) == []


def Test_CheckFile_TestTightFStringField_ExpectMissingSpaces( tmp_path: Path ) -> None:
   violations = _check( tmp_path, TIGHT_F_STRING )

   assert [ ( v.line, v.column, v.message ) for v in violations ] == [
      ( 1, 7, _missing_space_after( '{' ) ),
      ( 1, 8, _missing_space_after( '(' ) ),
      ( 1, 10, _missing_space_before( ')' ) ),
      ( 1, 11, _missing_space_before( '}' ) ),
   ]


def Test_CheckFile_TestSpacedAndEscapedFStringBraces_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, SPACED_F_STRING ) == []
