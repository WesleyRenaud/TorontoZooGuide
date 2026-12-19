from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.python_repeated_fixture_literal_style import PythonRepeatedFixtureLiteralStyle

FILE_NAME = 'sample_tests.py'
PHRASE = ' '.join( [ 'Repeated', 'phrase', 'here' ] )
DISPLAY_CLOCK = ' '.join( [ '9:30', 'AM' ] )
ANIMAL_NAME = ' '.join( [ 'Giant', 'Panda' ] )
REPEATED = f"def f() -> None:\n   a = '{ PHRASE }'\n   b = '{ PHRASE }'\n"
SINGLE = f"A = '{ PHRASE }'\n"
EXISTING_KEEPER = f"PHRASE = '{ PHRASE }'\n\n\ndef f() -> None:\n   a = PHRASE\n   b = '{ PHRASE }'\n"
LATE_KEEPER = f"def f() -> None:\n   a = '{ PHRASE }'\n   b = '{ PHRASE }'\n\n\nPHRASE = '{ PHRASE }'\n"
ANNOTATED_KEEPER = f"PHRASE: str = '{ PHRASE }'\n\n\ndef f() -> None:\n   a = '{ PHRASE }'\n"
BROKEN = 'def broken( -> None:\n'
WITH_IMPORTS = 'import os\n\nVALUE = 1\n'
WITH_DOCSTRING = '\'\'\'Doc.\'\'\' \n\nimport os\n'
ONLY_DOCSTRING = '\'\'\'Doc.\'\'\' \n'
NO_HEADER = 'VALUE = 1\n'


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


def Test_FixtureLiteralKind_TestClock_ExpectClock() -> None:
   assert PythonRepeatedFixtureLiteralStyle.fixture_literal_kind( ':'.join( [ '9', '30' ] ) ) == 'clock'


def Test_FixtureLiteralKind_TestDate_ExpectDate() -> None:
   assert PythonRepeatedFixtureLiteralStyle.fixture_literal_kind( '-'.join( [ '2026', '06', '15' ] ) ) == 'date'


def Test_FixtureLiteralKind_TestPhrase_ExpectPhrase() -> None:
   assert PythonRepeatedFixtureLiteralStyle.fixture_literal_kind( PHRASE ) == 'phrase'


def Test_FixtureLiteralKind_TestSql_ExpectNone() -> None:
   assert PythonRepeatedFixtureLiteralStyle.fixture_literal_kind( 'select name from animals' ) == None


def Test_FixtureLiteralKind_TestMultiline_ExpectNone() -> None:
   assert PythonRepeatedFixtureLiteralStyle.fixture_literal_kind( 'first line\nsecond line' ) == None


def Test_FixtureLiteralKind_TestSingleWord_ExpectNone() -> None:
   assert PythonRepeatedFixtureLiteralStyle.fixture_literal_kind( 'word' ) == None


def Test_FixtureLiteralKind_TestShortWords_ExpectNone() -> None:
   assert PythonRepeatedFixtureLiteralStyle.fixture_literal_kind( 'a b' ) == None


def Test_FixtureLiteralKind_TestNoLetters_ExpectNone() -> None:
   assert PythonRepeatedFixtureLiteralStyle.fixture_literal_kind( '!! !!' ) == None


def Test_IsTypeExpression_TestGenericType_ExpectTrue() -> None:
   assert PythonRepeatedFixtureLiteralStyle.is_type_expression( 'dict[ str, object ]' )


def Test_IsTypeExpression_TestUnionType_ExpectTrue() -> None:
   assert PythonRepeatedFixtureLiteralStyle.is_type_expression( 'int | str' )


def Test_IsTypeExpression_TestAttributeType_ExpectTrue() -> None:
   assert PythonRepeatedFixtureLiteralStyle.is_type_expression( 'tuple[ datetime.date, datetime.date ]' )


def Test_IsTypeExpression_TestVariadicTupleType_ExpectTrue() -> None:
   assert PythonRepeatedFixtureLiteralStyle.is_type_expression( 'tuple[ int, ... ]' )


def Test_IsTypeExpression_TestFixturePhrase_ExpectFalse() -> None:
   assert not PythonRepeatedFixtureLiteralStyle.is_type_expression( ANIMAL_NAME )


def Test_IsTypeExpression_TestPhraseWithOperatorWord_ExpectFalse() -> None:
   assert not PythonRepeatedFixtureLiteralStyle.is_type_expression( 'not found' )


def Test_FixtureLiteralKind_TestTypeExpression_ExpectNone() -> None:
   assert PythonRepeatedFixtureLiteralStyle.fixture_literal_kind( 'Mapping[ str, object ]' ) == None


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


def Test_FixtureLiterals_TestStringLiterals_ExpectSourceOrder() -> None:
   source = "B = 'Second phrase here'\nA = 'First phrase here'\n"
   literals = PythonRepeatedFixtureLiteralStyle.fixture_literals( _module( source ) )

   assert [ node.value for node in literals ] == [ 'Second phrase here', 'First phrase here' ]


def Test_FixtureLiterals_TestJoinedString_ExpectSkipped() -> None:
   source = f"A = f'{ PHRASE }'\n"

   assert PythonRepeatedFixtureLiteralStyle.fixture_literals( _module( source ) ) == []


def Test_SimpleStringAssignments_TestAssignAndAnnAssign_ExpectBoth() -> None:
   source = "A = 'one phrase'\nB: str = 'two phrase'\nC, D = 'three phrase', 'four phrase'\nE: str\n"
   assignments = PythonRepeatedFixtureLiteralStyle.simple_string_assignments( _module( source ) )

   assert [ PythonRepeatedFixtureLiteralStyle.assignment_name( a ) for a in assignments ] == [ 'A', 'B' ]


def Test_BoundNames_TestDefinitions_ExpectBoundNames() -> None:
   source = 'import os.path as osp\nfrom x import y\n\n\ndef f( a: int ) -> None:\n   b = a\n\n\nclass C():\n   pass\n'

   assert PythonRepeatedFixtureLiteralStyle.bound_names( _module( source ) ) == {
      'osp',
      'y',
      'f',
      'a',
      'b',
      'C',
   }


def Test_ConstantName_TestPhrase_ExpectUpperSnakeName() -> None:
   assert PythonRepeatedFixtureLiteralStyle.constant_name(
      'phrase',
      PHRASE,
      set() ) == 'REPEATED_PHRASE_HERE'


def Test_ConstantName_TestClock_ExpectTimeName() -> None:
   assert PythonRepeatedFixtureLiteralStyle.constant_name( 'clock', DISPLAY_CLOCK, set() ) == 'TIME_9_30_AM'


def Test_ConstantName_TestDate_ExpectDateName() -> None:
   assert PythonRepeatedFixtureLiteralStyle.constant_name(
      'date',
      '-'.join( [ '2026', '06', '15' ] ),
      set() ) == 'DATE_2026_06_15'


def Test_ConstantName_TestAccentedPhrase_ExpectAsciiName() -> None:
   assert PythonRepeatedFixtureLiteralStyle.constant_name( 'phrase', 'Café latte order', set() ) == 'CAFE_LATTE_ORDER'


def Test_ConstantName_TestLeadingDigit_ExpectTextPrefix() -> None:
   assert PythonRepeatedFixtureLiteralStyle.constant_name( 'phrase', '123 Main Street', set() ) == 'TEXT_123_MAIN_STREET'


def Test_ConstantName_TestKeyword_ExpectSuffix() -> None:
   assert PythonRepeatedFixtureLiteralStyle.constant_name( 'phrase', 'class', set() ) == 'CLASS'


def Test_ConstantName_TestTakenName_ExpectSuffix() -> None:
   taken = { 'REPEATED_PHRASE_HERE' }

   assert PythonRepeatedFixtureLiteralStyle.constant_name(
      'phrase',
      PHRASE,
      taken ) == 'REPEATED_PHRASE_HERE_2'


def Test_ConstantName_TestLongPhrase_ExpectTruncatedName() -> None:
   value = 'abcdefghijklmnopqrstuvwxyz abcdefghijklmnopqrstuvwxyz abcdefghijklmnopqrstuvwxyz'

   assert PythonRepeatedFixtureLiteralStyle.constant_name( 'phrase', value, set() ) == (
      'ABCDEFGHIJKLMNOPQRSTUVWXYZ_ABCDEFGHIJKLMNOPQRSTUVW' )


def Test_RepeatedFixturePlan_TestRepeatedPhrase_ExpectNewConstant() -> None:
   plan = PythonRepeatedFixtureLiteralStyle.repeated_fixture_plan( _module( REPEATED ) )

   assert plan[ PHRASE ].name == 'REPEATED_PHRASE_HERE'
   assert plan[ PHRASE ].keeper == None


def Test_RepeatedFixturePlan_TestSinglePhrase_ExpectEmptyPlan() -> None:
   assert PythonRepeatedFixtureLiteralStyle.repeated_fixture_plan( _module( SINGLE ) ) == {}


def Test_RepeatedFixturePlan_TestExistingKeeper_ExpectKeeperName() -> None:
   plan = PythonRepeatedFixtureLiteralStyle.repeated_fixture_plan( _module( EXISTING_KEEPER ) )

   assert plan[ PHRASE ].name == 'PHRASE'
   assert plan[ PHRASE ].keeper != None


def Test_FirstDefinitionLine_TestFunctionDefinition_ExpectLine() -> None:
   assert PythonRepeatedFixtureLiteralStyle.first_definition_line( _module( EXISTING_KEEPER ) ) == 4


def Test_FirstDefinitionLine_TestNoDefinitions_ExpectNone() -> None:
   assert PythonRepeatedFixtureLiteralStyle.first_definition_line( _module( SINGLE ) ) == None


def Test_ExecutesAtImport_TestInsideFunction_ExpectFalse() -> None:
   tree = _module( LATE_KEEPER )
   node = PythonRepeatedFixtureLiteralStyle.fixture_literals( tree )[ 0 ]

   assert PythonRepeatedFixtureLiteralStyle.executes_at_import( node, tree ) == False


def Test_ExecutesAtImport_TestModuleLevel_ExpectTrue() -> None:
   tree = _module( SINGLE )
   node = PythonRepeatedFixtureLiteralStyle.fixture_literals( tree )[ 0 ]

   assert PythonRepeatedFixtureLiteralStyle.executes_at_import( node, tree ) == True


def Test_KeeperMustMove_TestKeeperAfterDefinition_ExpectTrue() -> None:
   tree = _module( LATE_KEEPER )
   plan = PythonRepeatedFixtureLiteralStyle.repeated_fixture_plan( tree )
   _name, keeper, _node = plan[ PHRASE ]
   nodes = PythonRepeatedFixtureLiteralStyle.fixture_literals( tree )

   assert keeper != None
   assert PythonRepeatedFixtureLiteralStyle.keeper_must_move( keeper, nodes, tree ) == True


def Test_KeeperMustMove_TestKeeperBeforeUses_ExpectFalse() -> None:
   tree = _module( EXISTING_KEEPER )
   plan = PythonRepeatedFixtureLiteralStyle.repeated_fixture_plan( tree )
   _name, keeper, _node = plan[ PHRASE ]
   nodes = PythonRepeatedFixtureLiteralStyle.fixture_literals( tree )

   assert keeper != None
   assert PythonRepeatedFixtureLiteralStyle.keeper_must_move( keeper, nodes, tree ) == False


def Test_LineStarts_TestTwoLines_ExpectOffsets() -> None:
   assert PythonRepeatedFixtureLiteralStyle.line_starts( 'ab\ncd' ) == [ 0, 3 ]


def Test_SourcePosition_TestMultibyteCharacter_ExpectCharacterOffset() -> None:
   source = 'x = \'é\'\n'
   starts = PythonRepeatedFixtureLiteralStyle.line_starts( source )

   assert PythonRepeatedFixtureLiteralStyle.source_position( source, starts, 1, 7 ) == 6


def Test_StatementSpan_TestStatement_ExpectLineSpan() -> None:
   source = 'A = 1\nB = 2\n'
   starts = PythonRepeatedFixtureLiteralStyle.line_starts( source )
   statement = _module( source ).body[ 0 ]

   assert PythonRepeatedFixtureLiteralStyle.statement_span( starts, statement, len( source ) ) == ( 0, 6 )


def Test_QuoteLiteral_TestPlainValue_ExpectSingleQuotes() -> None:
   assert PythonRepeatedFixtureLiteralStyle.quote_literal( 'plain' ) == "'plain'"


def Test_QuoteLiteral_TestSingleQuote_ExpectRepr() -> None:
   value = "it's"

   assert PythonRepeatedFixtureLiteralStyle.quote_literal( value ) == repr( value )


def Test_InsertOffset_TestImports_ExpectAfterImports() -> None:
   starts = PythonRepeatedFixtureLiteralStyle.line_starts( WITH_IMPORTS )

   assert PythonRepeatedFixtureLiteralStyle.insert_offset(
      _module( WITH_IMPORTS ),
      starts,
      WITH_IMPORTS ) == len( 'import os\n' ) + 1


def Test_InsertOffset_TestDocstringAndImport_ExpectAfterImport() -> None:
   starts = PythonRepeatedFixtureLiteralStyle.line_starts( WITH_DOCSTRING )

   assert PythonRepeatedFixtureLiteralStyle.insert_offset(
      _module( WITH_DOCSTRING ),
      starts,
      WITH_DOCSTRING ) == len( WITH_DOCSTRING )


def Test_InsertOffset_TestOnlyDocstring_ExpectAfterDocstring() -> None:
   starts = PythonRepeatedFixtureLiteralStyle.line_starts( ONLY_DOCSTRING )

   assert PythonRepeatedFixtureLiteralStyle.insert_offset(
      _module( ONLY_DOCSTRING ),
      starts,
      ONLY_DOCSTRING ) == 0


def Test_InsertOffset_TestNoHeader_ExpectStart() -> None:
   starts = PythonRepeatedFixtureLiteralStyle.line_starts( NO_HEADER )

   assert PythonRepeatedFixtureLiteralStyle.insert_offset(
      _module( NO_HEADER ),
      starts,
      NO_HEADER ) == 0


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
