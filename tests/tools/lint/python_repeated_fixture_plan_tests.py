from __future__ import annotations

import ast

from tools.lint.python_fixture_literal_collector import PythonFixtureLiteralCollector
from tools.lint.python_repeated_fixture_plan import PythonRepeatedFixturePlan

PHRASE = ' '.join( [ 'Repeated', 'phrase', 'here' ] )
REPEATED = f"def f() -> None:\n   a = '{ PHRASE }'\n   b = '{ PHRASE }'\n"
SINGLE = f"A = '{ PHRASE }'\n"
EXISTING_KEEPER = f"PHRASE = '{ PHRASE }'\n\n\ndef f() -> None:\n   a = PHRASE\n   b = '{ PHRASE }'\n"
LATE_KEEPER = f"def f() -> None:\n   a = '{ PHRASE }'\n   b = '{ PHRASE }'\n\n\nPHRASE = '{ PHRASE }'\n"
ANNOTATED_KEEPER = f"PHRASE: str = '{ PHRASE }'\n\n\ndef f() -> None:\n   a = '{ PHRASE }'\n"


def _keeper( tree: ast.Module ) -> ast.Assign | ast.AnnAssign:
   keeper = PythonRepeatedFixturePlan.repeated_fixture_plan( tree )[ PHRASE ].keeper
   return keeper


def Test_RepeatedFixturePlan_TestRepeatedPhrase_ExpectNewConstant() -> None:
   plan = PythonRepeatedFixturePlan.repeated_fixture_plan( ast.parse( REPEATED ) )

   assert plan[ PHRASE ].name == 'REPEATED_PHRASE_HERE'
   assert plan[ PHRASE ].keeper == None


def Test_RepeatedFixturePlan_TestSinglePhrase_ExpectEmptyPlan() -> None:
   assert PythonRepeatedFixturePlan.repeated_fixture_plan( ast.parse( SINGLE ) ) == {}


def Test_RepeatedFixturePlan_TestExistingKeeper_ExpectKeeperName() -> None:
   plan = PythonRepeatedFixturePlan.repeated_fixture_plan( ast.parse( EXISTING_KEEPER ) )

   assert plan[ PHRASE ].name == 'PHRASE'
   assert plan[ PHRASE ].keeper != None


def Test_RepeatedFixturePlan_TestAnnotatedKeeper_ExpectKeeperName() -> None:
   plan = PythonRepeatedFixturePlan.repeated_fixture_plan( ast.parse( ANNOTATED_KEEPER ) )

   assert plan[ PHRASE ].name == 'PHRASE'
   assert plan[ PHRASE ].node != None


def Test_RepeatedFixturePlan_TestRepeatedClock_ExpectTimeName() -> None:
   clock = ' '.join( [ '9:30', 'AM' ] )
   plan = PythonRepeatedFixturePlan.repeated_fixture_plan(
      ast.parse( f"def f() -> None:\n   a = '{ clock }'\n   b = '{ clock }'\n" ) )

   assert plan[ clock ].name == 'TIME_9_30_AM'


def Test_RepeatedFixturePlan_TestTakenName_ExpectSuffixedName() -> None:
   plan = PythonRepeatedFixturePlan.repeated_fixture_plan(
      ast.parse( f"REPEATED_PHRASE_HERE = 1\n\n\ndef f() -> None:\n   a = '{ PHRASE }'\n   b = '{ PHRASE }'\n" ) )

   assert plan[ PHRASE ].name == 'REPEATED_PHRASE_HERE_2'


def Test_FirstDefinitionLine_TestFunctionDefinition_ExpectLine() -> None:
   assert PythonRepeatedFixturePlan.first_definition_line( ast.parse( EXISTING_KEEPER ) ) == 4


def Test_FirstDefinitionLine_TestClassBeforeFunction_ExpectClassLine() -> None:
   source = 'class C():\n   pass\n\n\ndef f() -> None:\n   pass\n'

   assert PythonRepeatedFixturePlan.first_definition_line( ast.parse( source ) ) == 1


def Test_FirstDefinitionLine_TestNoDefinitions_ExpectNone() -> None:
   assert PythonRepeatedFixturePlan.first_definition_line( ast.parse( SINGLE ) ) == None


def Test_ExecutesAtImport_TestInsideFunction_ExpectFalse() -> None:
   tree = ast.parse( LATE_KEEPER )
   node = PythonFixtureLiteralCollector.fixture_literals( tree )[ 0 ]

   assert PythonRepeatedFixturePlan.executes_at_import( node, tree ) == False


def Test_ExecutesAtImport_TestModuleLevel_ExpectTrue() -> None:
   tree = ast.parse( SINGLE )
   node = PythonFixtureLiteralCollector.fixture_literals( tree )[ 0 ]

   assert PythonRepeatedFixturePlan.executes_at_import( node, tree ) == True


def Test_ExecutesAtImport_TestInsideClass_ExpectTrue() -> None:
   tree = ast.parse( f"class C():\n   a = '{ PHRASE }'\n" )
   node = PythonFixtureLiteralCollector.fixture_literals( tree )[ 0 ]

   assert PythonRepeatedFixturePlan.executes_at_import( node, tree ) == True


def Test_KeeperMustMove_TestKeeperAfterDefinition_ExpectTrue() -> None:
   tree = ast.parse( LATE_KEEPER )
   nodes = PythonFixtureLiteralCollector.fixture_literals( tree )

   assert PythonRepeatedFixturePlan.keeper_must_move( _keeper( tree ), nodes, tree ) == True


def Test_KeeperMustMove_TestKeeperBeforeUses_ExpectFalse() -> None:
   tree = ast.parse( EXISTING_KEEPER )
   nodes = PythonFixtureLiteralCollector.fixture_literals( tree )

   assert PythonRepeatedFixturePlan.keeper_must_move( _keeper( tree ), nodes, tree ) == False
