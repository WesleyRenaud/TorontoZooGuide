from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.python_repeated_fixture_literal_style import PythonRepeatedFixtureLiteralStyle

FILE_NAME = 'sample_tests.py'
PHRASE = ' '.join( [ 'Repeated', 'phrase', 'here' ] )
ANIMAL_NAME = ' '.join( [ 'Giant', 'Panda' ] )
REPEATED = f"def f() -> None:\n   a = '{ PHRASE }'\n   b = '{ PHRASE }'\n"
SINGLE = f"A = '{ PHRASE }'\n"
EXISTING_KEEPER = f"PHRASE = '{ PHRASE }'\n\n\ndef f() -> None:\n   a = PHRASE\n   b = '{ PHRASE }'\n"
LATE_KEEPER = f"def f() -> None:\n   a = '{ PHRASE }'\n   b = '{ PHRASE }'\n\n\nPHRASE = '{ PHRASE }'\n"
ANNOTATED_KEEPER = f"PHRASE: str = '{ PHRASE }'\n\n\ndef f() -> None:\n   a = '{ PHRASE }'\n"
BROKEN = 'def broken( -> None:\n'


def _write( tmp_path: Path, source: str ) -> Path:
   path = tmp_path / FILE_NAME
   path.write_text( source )
   return path


def _module( source: str ) -> ast.Module:
   return ast.parse( source )


def _repeated_message( path: Path, line: int, value: str ) -> str:
   return AppStringProvider.format(
      'lint.messages.repeatedFixtureLiteral',
      path=path.as_posix(),
      line=line,
      value=repr( value ) )


def Test_CheckRepeatedFixtureLiterals_TestRepeatedTypeExpression_ExpectNoViolations( tmp_path: Path ) -> None:
   path = _write(
      tmp_path,
      "def f() -> None:\n   a = _annotation( 'tuple[ int, str ]' )\n   b = _annotation( 'tuple[ int, str ]' )\n" )

   assert PythonRepeatedFixtureLiteralStyle.check_repeated_fixture_literals( path, _module( path.read_text() ) ) == []


def Test_CheckRepeatedFixtureLiterals_TestRepeatedAnimalName_ExpectViolations( tmp_path: Path ) -> None:
   path = _write(
      tmp_path,
      f"def f() -> None:\n   a = '{ ANIMAL_NAME }'\n   b = '{ ANIMAL_NAME }'\n" )

   assert PythonRepeatedFixtureLiteralStyle.check_repeated_fixture_literals(
      path,
      _module( path.read_text() ) ) == [
      _repeated_message( path, 2, ANIMAL_NAME ),
      _repeated_message( path, 3, ANIMAL_NAME ),
   ]


def Test_CheckRepeatedFixtureLiterals_TestRepeatedPhrase_ExpectViolations( tmp_path: Path ) -> None:
   path = _write( tmp_path, REPEATED )

   assert PythonRepeatedFixtureLiteralStyle.check_repeated_fixture_literals(
      path,
      _module( REPEATED ) ) == [
      _repeated_message( path, 2, PHRASE ),
      _repeated_message( path, 3, PHRASE ),
   ]


def Test_CheckRepeatedFixtureLiterals_TestExistingKeeper_ExpectUseViolationOnly( tmp_path: Path ) -> None:
   path = _write( tmp_path, EXISTING_KEEPER )

   assert PythonRepeatedFixtureLiteralStyle.check_repeated_fixture_literals(
      path,
      _module( EXISTING_KEEPER ) ) == [
      _repeated_message( path, 6, PHRASE ),
   ]


def Test_CheckRepeatedFixtureLiterals_TestLateKeeper_ExpectKeeperViolation( tmp_path: Path ) -> None:
   path = _write( tmp_path, LATE_KEEPER )

   assert PythonRepeatedFixtureLiteralStyle.check_repeated_fixture_literals(
      path,
      _module( LATE_KEEPER ) ) == [
      _repeated_message( path, 2, PHRASE ),
      _repeated_message( path, 3, PHRASE ),
      _repeated_message( path, 6, PHRASE ),
   ]


def Test_CheckRepeatedFixtureLiterals_TestSinglePhrase_ExpectNoViolations( tmp_path: Path ) -> None:
   path = _write( tmp_path, SINGLE )

   assert PythonRepeatedFixtureLiteralStyle.check_repeated_fixture_literals(
      path,
      _module( SINGLE ) ) == []


def Test_FixRepeatedFixtureLiterals_TestRepeatedPhrase_ExpectConstantInserted( tmp_path: Path ) -> None:
   path = _write( tmp_path, REPEATED )

   PythonRepeatedFixtureLiteralStyle.fix_repeated_fixture_literals( path )

   assert path.read_text() == (
      f"REPEATED_PHRASE_HERE = '{ PHRASE }'\n\n"
      'def f() -> None:\n'
      '   a = REPEATED_PHRASE_HERE\n'
      '   b = REPEATED_PHRASE_HERE\n' )


def Test_FixRepeatedFixtureLiterals_TestExistingKeeper_ExpectKeeperReused( tmp_path: Path ) -> None:
   path = _write( tmp_path, EXISTING_KEEPER )

   PythonRepeatedFixtureLiteralStyle.fix_repeated_fixture_literals( path )

   assert path.read_text() == (
      f"PHRASE = '{ PHRASE }'\n\n\n"
      'def f() -> None:\n'
      '   a = PHRASE\n'
      '   b = PHRASE\n' )


def Test_FixRepeatedFixtureLiterals_TestLateKeeper_ExpectKeeperMoved( tmp_path: Path ) -> None:
   path = _write( tmp_path, LATE_KEEPER )

   PythonRepeatedFixtureLiteralStyle.fix_repeated_fixture_literals( path )

   assert path.read_text() == (
      f"PHRASE = '{ PHRASE }'\n\n"
      'def f() -> None:\n'
      '   a = PHRASE\n'
      '   b = PHRASE\n\n\n' )


def Test_FixRepeatedFixtureLiterals_TestAnnotatedKeeper_ExpectKeeperReused( tmp_path: Path ) -> None:
   path = _write( tmp_path, ANNOTATED_KEEPER )

   PythonRepeatedFixtureLiteralStyle.fix_repeated_fixture_literals( path )

   assert path.read_text() == (
      f"PHRASE: str = '{ PHRASE }'\n\n\n"
      'def f() -> None:\n'
      '   a = PHRASE\n' )


def Test_FixRepeatedFixtureLiterals_TestSinglePhrase_ExpectUnchanged( tmp_path: Path ) -> None:
   path = _write( tmp_path, SINGLE )

   PythonRepeatedFixtureLiteralStyle.fix_repeated_fixture_literals( path )

   assert path.read_text() == SINGLE


def Test_FixRepeatedFixtureLiterals_TestSyntaxError_ExpectUnchanged( tmp_path: Path ) -> None:
   path = _write( tmp_path, BROKEN )

   PythonRepeatedFixtureLiteralStyle.fix_repeated_fixture_literals( path )

   assert path.read_text() == BROKEN
