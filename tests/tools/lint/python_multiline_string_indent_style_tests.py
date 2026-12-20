from __future__ import annotations

from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_multiline_string_indent_style import PythonMultilineStringIndentStyle

FILE_NAME = 'sample.py'


def _check( tmp_path: Path, source: str ) -> list[ HouseStyleViolation ]:
   return PythonMultilineStringIndentStyle.check_file(
      tmp_path / FILE_NAME,
      source )


def _message( expected: int, found: int ) -> str:
   return AppStringProvider.format(
      'lint.messages.multilineStringIndent',
      expected=expected,
      found=found )


def Test_CheckFile_TestSingleLineStrings_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, 'A = \'one\'\nB = "two"\n' ) == []


def Test_CheckFile_TestIndentedMultilineString_ExpectNoViolations( tmp_path: Path ) -> None:
   source = 'def f() -> str:\n   return """   SELECT\n               a.SPECIES\n            """\n'

   assert _check( tmp_path, source ) == []


def Test_CheckFile_TestMultilineDocstring_ExpectNoViolations( tmp_path: Path ) -> None:
   source = 'def f() -> None:\n   """Summary.\n\n      Details.\n   """\n'

   assert _check( tmp_path, source ) == []


def Test_CheckFile_TestModuleLevelMultilineString_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, 'PAGE = """\n<h1>Zoo</h1>\n"""\n' ) == []


def Test_CheckFile_TestBlankContinuationLine_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, 'def f() -> str:\n   return """a\n\n   b"""\n' ) == []


def Test_CheckFile_TestDedentedStringArgument_ExpectViolations( tmp_path: Path ) -> None:
   source = 'def f() -> None:\n   g(\n      r\'\'\'class A(\n      B ):\n\n   COUNT = 1\n\'\'\',\n   )\n'
   path = ( tmp_path / FILE_NAME ).as_posix()

   assert _check( tmp_path, source ) == [
      HouseStyleViolation( path, 6, 4, _message( 6, 3 ) ),
      HouseStyleViolation( path, 7, 1, _message( 6, 0 ) ),
   ]


def Test_CheckFile_TestDedentedClosingQuotes_ExpectViolation( tmp_path: Path ) -> None:
   source = 'def f() -> str:\n   return """a\n      b\n"""\n'

   assert [ ( v.line, v.column, v.message ) for v in _check( tmp_path, source ) ] == [
      ( 4, 1, _message( 3, 0 ) ),
   ]


def Test_CheckFile_TestMultilineFString_ExpectViolationsOnlyWhenDedented( tmp_path: Path ) -> None:
   aligned = 'def f( n: int ) -> str:\n   return f"""a {\n      n }\n   """\n'
   dedented = 'def f( n: int ) -> str:\n   return f"""a {\n      n }\n"""\n'

   assert _check( tmp_path, aligned ) == []
   assert [ v.line for v in _check( tmp_path, dedented ) ] == [ 4 ]
