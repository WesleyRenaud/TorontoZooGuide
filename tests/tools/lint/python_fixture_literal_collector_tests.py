from __future__ import annotations

import ast

from tools.lint.python_fixture_literal_collector import PythonFixtureLiteralCollector

PHRASE = ' '.join( [ 'Repeated', 'phrase', 'here' ] )
FIRST_PHRASE = ' '.join( [ 'First', 'phrase', 'here' ] )
SECOND_PHRASE = ' '.join( [ 'Second', 'phrase', 'here' ] )
THIRD_PHRASE = ' '.join( [ 'Third', 'phrase', 'here' ] )
FOURTH_PHRASE = ' '.join( [ 'Fourth', 'phrase', 'here' ] )
OTHER_PHRASE = ' '.join( [ 'Other', 'phrase', 'here' ] )


def Test_FixtureLiterals_TestStringLiterals_ExpectSourceOrder() -> None:
   source = f"B = '{ SECOND_PHRASE }'\nA = '{ FIRST_PHRASE }'\n"
   literals = PythonFixtureLiteralCollector.fixture_literals( ast.parse( source ) )

   assert [ node.value for node in literals ] == [ SECOND_PHRASE, FIRST_PHRASE ]


def Test_FixtureLiterals_TestSameLine_ExpectColumnOrder() -> None:
   source = (
      f"A = [ '{ SECOND_PHRASE }', '{ FIRST_PHRASE }' ]\n"
      f"B = ( '{ THIRD_PHRASE }', '{ FOURTH_PHRASE }' )\n" )
   literals = PythonFixtureLiteralCollector.fixture_literals( ast.parse( source ) )

   assert [ node.value for node in literals ] == [
      SECOND_PHRASE,
      FIRST_PHRASE,
      THIRD_PHRASE,
      FOURTH_PHRASE,
   ]


def Test_FixtureLiterals_TestJoinedString_ExpectSkipped() -> None:
   source = f"A = f'{ PHRASE }'\n"

   assert PythonFixtureLiteralCollector.fixture_literals( ast.parse( source ) ) == []


def Test_FixtureLiterals_TestDocstrings_ExpectSkipped() -> None:
   source = f"'''{ PHRASE }'''\n\n\ndef f() -> None:\n   '''{ PHRASE }'''\n\n\nclass C():\n   '''{ PHRASE }'''\n"

   assert PythonFixtureLiteralCollector.fixture_literals( ast.parse( source ) ) == []


def Test_FixtureLiterals_TestNonStringConstant_ExpectSkipped() -> None:
   source = 'A = 5\nB = None\n'

   assert PythonFixtureLiteralCollector.fixture_literals( ast.parse( source ) ) == []


def Test_FixtureLiterals_TestNonFixtureStrings_ExpectSkipped() -> None:
   source = "A = 'word'\nB = 'select name from animals'\nC = 'dict[ str, object ]'\n"

   assert PythonFixtureLiteralCollector.fixture_literals( ast.parse( source ) ) == []


def Test_GroupFixtureLiterals_TestRepeatedValue_ExpectGrouped() -> None:
   source = f"def f() -> None:\n   a = '{ PHRASE }'\n   b = '{ OTHER_PHRASE }'\n   c = '{ PHRASE }'\n"
   grouped = PythonFixtureLiteralCollector.group_fixture_literals( ast.parse( source ) )

   assert list( grouped ) == [ PHRASE, OTHER_PHRASE ]
   assert [ node.lineno for node in grouped[ PHRASE ] ] == [ 2, 4 ]
   assert [ node.lineno for node in grouped[ OTHER_PHRASE ] ] == [ 3 ]


def Test_GroupFixtureLiterals_TestNoFixtureLiterals_ExpectEmpty() -> None:
   assert PythonFixtureLiteralCollector.group_fixture_literals( ast.parse( 'A = 1\n' ) ) == {}
