from __future__ import annotations

import ast

from tools.lint.python_fixture_constant_name import PythonFixtureConstantName

PHRASE = ' '.join( [ 'Repeated', 'phrase', 'here' ] )
DISPLAY_CLOCK = ' '.join( [ '9:30', 'AM' ] )


def Test_SimpleStringAssignments_TestAssignAndAnnAssign_ExpectBoth() -> None:
   source = "A = 'one phrase'\nB: str = 'two phrase'\nC, D = 'three phrase', 'four phrase'\nE: str\n"
   assignments = PythonFixtureConstantName.simple_string_assignments( ast.parse( source ) )

   assert [ PythonFixtureConstantName.assignment_name( a ) for a in assignments ] == [ 'A', 'B' ]


def Test_SimpleStringAssignments_TestNonStringAndNested_ExpectSkipped() -> None:
   source = "A = 1\nB: int = 2\nC = 'a' + 'b'\n\n\ndef f() -> None:\n   D = 'nested phrase'\n\n\nE.x = 'attribute phrase'\n"

   assert PythonFixtureConstantName.simple_string_assignments( ast.parse( source ) ) == []


def Test_AssignmentName_TestAssign_ExpectTargetName() -> None:
   statement = ast.parse( "NAME = 'value'" ).body[ 0 ]
   assert isinstance( statement, ast.Assign )

   assert PythonFixtureConstantName.assignment_name( statement ) == 'NAME'


def Test_AssignmentName_TestAnnAssign_ExpectTargetName() -> None:
   statement = ast.parse( "NAME: str = 'value'" ).body[ 0 ]
   assert isinstance( statement, ast.AnnAssign )

   assert PythonFixtureConstantName.assignment_name( statement ) == 'NAME'


def Test_BoundNames_TestDefinitions_ExpectBoundNames() -> None:
   source = 'import os.path as osp\nfrom x import y\n\n\ndef f( a: int ) -> None:\n   b = a\n\n\nclass C():\n   pass\n'

   assert PythonFixtureConstantName.bound_names( ast.parse( source ) ) == {
      'osp',
      'y',
      'f',
      'a',
      'b',
      'C',
   }


def Test_BoundNames_TestDottedImport_ExpectTopLevelName() -> None:
   assert PythonFixtureConstantName.bound_names( ast.parse( 'import os.path\n' ) ) == { 'os' }


def Test_BoundNames_TestAsyncFunction_ExpectBoundNames() -> None:
   assert PythonFixtureConstantName.bound_names( ast.parse( 'async def f() -> None:\n   pass\n' ) ) == { 'f' }


def Test_ConstantName_TestPhrase_ExpectUpperSnakeName() -> None:
   assert PythonFixtureConstantName.constant_name(
      'phrase',
      PHRASE,
      set() ) == 'REPEATED_PHRASE_HERE'


def Test_ConstantName_TestClock_ExpectTimeName() -> None:
   assert PythonFixtureConstantName.constant_name( 'clock', DISPLAY_CLOCK, set() ) == 'TIME_9_30_AM'


def Test_ConstantName_TestDate_ExpectDateName() -> None:
   assert PythonFixtureConstantName.constant_name(
      'date',
      '-'.join( [ '2026', '06', '15' ] ),
      set() ) == 'DATE_2026_06_15'


def Test_ConstantName_TestAccentedPhrase_ExpectAsciiName() -> None:
   assert PythonFixtureConstantName.constant_name( 'phrase', 'Café latte order', set() ) == 'CAFE_LATTE_ORDER'


def Test_ConstantName_TestLeadingDigit_ExpectTextPrefix() -> None:
   assert PythonFixtureConstantName.constant_name( 'phrase', '123 Main Street', set() ) == 'TEXT_123_MAIN_STREET'


def Test_ConstantName_TestNoNameCharacters_ExpectTextPrefix() -> None:
   assert PythonFixtureConstantName.constant_name( 'phrase', '!!!', set() ) == 'TEXT'


def Test_ConstantName_TestKeyword_ExpectUnchangedName() -> None:
   assert PythonFixtureConstantName.constant_name( 'phrase', 'class', set() ) == 'CLASS'


def Test_ConstantName_TestTakenName_ExpectSuffix() -> None:
   taken = { 'REPEATED_PHRASE_HERE' }

   assert PythonFixtureConstantName.constant_name(
      'phrase',
      PHRASE,
      taken ) == 'REPEATED_PHRASE_HERE_2'
   assert 'REPEATED_PHRASE_HERE_2' in taken


def Test_ConstantName_TestTakenSuffix_ExpectNextSuffix() -> None:
   taken = { 'REPEATED_PHRASE_HERE', 'REPEATED_PHRASE_HERE_2' }

   assert PythonFixtureConstantName.constant_name(
      'phrase',
      PHRASE,
      taken ) == 'REPEATED_PHRASE_HERE_3'


def Test_ConstantName_TestLongPhrase_ExpectTruncatedName() -> None:
   value = 'abcdefghijklmnopqrstuvwxyz abcdefghijklmnopqrstuvwxyz abcdefghijklmnopqrstuvwxyz'

   assert PythonFixtureConstantName.constant_name( 'phrase', value, set() ) == (
      'ABCDEFGHIJKLMNOPQRSTUVWXYZ_ABCDEFGHIJKLMNOPQRSTUVW' )
