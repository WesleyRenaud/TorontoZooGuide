from __future__ import annotations

import ast
from pathlib import Path

from tools.lint.python_fixture_literal_collector import PythonFixtureLiteralCollector
from tools.lint.python_fixture_literal_source import PythonFixtureLiteralSource
from tools.lint.python_repeated_fixture_literal_fixer import PythonRepeatedFixtureLiteralFixer
from tools.lint.python_repeated_fixture_plan import PythonRepeatedFixturePlan
from tools.lint.source_edit import SourceEdit

FILE_NAME = 'sample_tests.py'
PHRASE = ' '.join( [ 'Repeated', 'phrase', 'here' ] )
OTHER_PHRASE = ' '.join( [ 'Another', 'phrase', 'here' ] )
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


def Test_FixRepeatedFixtureLiterals_TestRepeatedPhrase_ExpectConstantInserted( tmp_path: Path ) -> None:
   path = _write( tmp_path, REPEATED )

   PythonRepeatedFixtureLiteralFixer.fix_repeated_fixture_literals( path )

   assert path.read_text() == (
      f"REPEATED_PHRASE_HERE = '{ PHRASE }'\n\n"
      'def f() -> None:\n'
      '   a = REPEATED_PHRASE_HERE\n'
      '   b = REPEATED_PHRASE_HERE\n' )


def Test_FixRepeatedFixtureLiterals_TestExistingKeeper_ExpectKeeperReused( tmp_path: Path ) -> None:
   path = _write( tmp_path, EXISTING_KEEPER )

   PythonRepeatedFixtureLiteralFixer.fix_repeated_fixture_literals( path )

   assert path.read_text() == (
      f"PHRASE = '{ PHRASE }'\n\n\n"
      'def f() -> None:\n'
      '   a = PHRASE\n'
      '   b = PHRASE\n' )


def Test_FixRepeatedFixtureLiterals_TestLateKeeper_ExpectKeeperMoved( tmp_path: Path ) -> None:
   path = _write( tmp_path, LATE_KEEPER )

   PythonRepeatedFixtureLiteralFixer.fix_repeated_fixture_literals( path )

   assert path.read_text() == (
      f"PHRASE = '{ PHRASE }'\n\n"
      'def f() -> None:\n'
      '   a = PHRASE\n'
      '   b = PHRASE\n\n\n' )


def Test_FixRepeatedFixtureLiterals_TestAnnotatedKeeper_ExpectKeeperReused( tmp_path: Path ) -> None:
   path = _write( tmp_path, ANNOTATED_KEEPER )

   PythonRepeatedFixtureLiteralFixer.fix_repeated_fixture_literals( path )

   assert path.read_text() == (
      f"PHRASE: str = '{ PHRASE }'\n\n\n"
      'def f() -> None:\n'
      '   a = PHRASE\n' )


def Test_FixRepeatedFixtureLiterals_TestSinglePhrase_ExpectUnchanged( tmp_path: Path ) -> None:
   path = _write( tmp_path, SINGLE )

   PythonRepeatedFixtureLiteralFixer.fix_repeated_fixture_literals( path )

   assert path.read_text() == SINGLE


def Test_FixRepeatedFixtureLiterals_TestSyntaxError_ExpectUnchanged( tmp_path: Path ) -> None:
   path = _write( tmp_path, BROKEN )

   PythonRepeatedFixtureLiteralFixer.fix_repeated_fixture_literals( path )

   assert path.read_text() == BROKEN


def Test_FixRepeatedFixtureLiterals_TestTwoPhrases_ExpectConstantsSortedByName( tmp_path: Path ) -> None:
   path = _write(
      tmp_path,
      f"def f() -> None:\n   a = '{ PHRASE }'\n   b = '{ OTHER_PHRASE }'\n   c = '{ PHRASE }'\n   d = '{ OTHER_PHRASE }'\n" )

   PythonRepeatedFixtureLiteralFixer.fix_repeated_fixture_literals( path )

   assert path.read_text() == (
      f"ANOTHER_PHRASE_HERE = '{ OTHER_PHRASE }'\n"
      f"REPEATED_PHRASE_HERE = '{ PHRASE }'\n\n"
      'def f() -> None:\n'
      '   a = REPEATED_PHRASE_HERE\n'
      '   b = ANOTHER_PHRASE_HERE\n'
      '   c = REPEATED_PHRASE_HERE\n'
      '   d = ANOTHER_PHRASE_HERE\n' )


def Test_FixRepeatedFixtureLiterals_TestImports_ExpectConstantsAfterImports( tmp_path: Path ) -> None:
   path = _write( tmp_path, 'import os\n\n\n' + REPEATED )

   PythonRepeatedFixtureLiteralFixer.fix_repeated_fixture_literals( path )

   assert path.read_text() == (
      'import os\n\n'
      f"REPEATED_PHRASE_HERE = '{ PHRASE }'\n\n"
      'def f() -> None:\n'
      '   a = REPEATED_PHRASE_HERE\n'
      '   b = REPEATED_PHRASE_HERE\n' )


def Test_FixRepeatedFixtureLiterals_TestApostrophePhrase_ExpectReprQuoted( tmp_path: Path ) -> None:
   phrase = ' '.join( [ "it's", 'fine' ] )
   path = _write( tmp_path, f'def f() -> None:\n   a = "{ phrase }"\n   b = "{ phrase }"\n' )

   PythonRepeatedFixtureLiteralFixer.fix_repeated_fixture_literals( path )

   assert path.read_text() == (
      f'IT_S_FINE = { repr( phrase ) }\n\n'
      'def f() -> None:\n'
      '   a = IT_S_FINE\n'
      '   b = IT_S_FINE\n' )


def Test_FixRepeatedFixtureLiterals_TestModuleLevelRepeatedUse_ExpectFirstAssignmentReused( tmp_path: Path ) -> None:
   path = _write( tmp_path, f"A = '{ PHRASE }'\nB = '{ PHRASE }'\n" )

   PythonRepeatedFixtureLiteralFixer.fix_repeated_fixture_literals( path )

   assert path.read_text() == (
      f"A = '{ PHRASE }'\n"
      'B = A\n' )


def Test_FixRepeatedFixtureLiterals_TestClockAndDate_ExpectNamedConstants( tmp_path: Path ) -> None:
   clock = ' '.join( [ '9:30', 'AM' ] )
   date = '-'.join( [ '2026', '06', '15' ] )
   path = _write(
      tmp_path,
      f"def f() -> None:\n   a = '{ clock }'\n   b = '{ clock }'\n   c = '{ date }'\n   d = '{ date }'\n" )

   PythonRepeatedFixtureLiteralFixer.fix_repeated_fixture_literals( path )

   assert path.read_text() == (
      f"DATE_2026_06_15 = '{ date }'\n"
      f"TIME_9_30_AM = '{ clock }'\n\n"
      'def f() -> None:\n'
      '   a = TIME_9_30_AM\n'
      '   b = TIME_9_30_AM\n'
      '   c = DATE_2026_06_15\n'
      '   d = DATE_2026_06_15\n' )


def Test_FixedSource_TestMixedPhrases_ExpectOnlyRepeatedPhraseFixed() -> None:
   source = f"X = 'Solo phrase here'\n\n\ndef f() -> None:\n   a = '{ PHRASE }'\n   b = '{ PHRASE }'\n"

   assert PythonRepeatedFixtureLiteralFixer.fixed_source( source, ast.parse( source ) ) == (
      f"REPEATED_PHRASE_HERE = '{ PHRASE }'\n\n"
      "X = 'Solo phrase here'\n\n\n"
      'def f() -> None:\n'
      '   a = REPEATED_PHRASE_HERE\n'
      '   b = REPEATED_PHRASE_HERE\n' )


def Test_FixedSource_TestOverlappingEdits_ExpectUnchanged() -> None:
   source = (
      f"def f() -> None:\n   a = '{ PHRASE }'\n   b = '{ PHRASE }'\n"
      f"   c = '{ OTHER_PHRASE }'\n   d = '{ OTHER_PHRASE }'\n\n\n"
      f"PHRASE = '{ PHRASE }'; e = '{ OTHER_PHRASE }'\n" )

   assert PythonRepeatedFixtureLiteralFixer.fixed_source( source, ast.parse( source ) ) == source


def Test_FixedSource_TestExistingKeeper_ExpectNoInsertedDefinitions() -> None:
   assert PythonRepeatedFixtureLiteralFixer.fixed_source(
      EXISTING_KEEPER,
      ast.parse( EXISTING_KEEPER ) ) == (
      f"PHRASE = '{ PHRASE }'\n\n\n"
      'def f() -> None:\n'
      '   a = PHRASE\n'
      '   b = PHRASE\n' )


def Test_FixedSource_TestSingleLineAfterImports_ExpectBlankLineBeforeConstants() -> None:
   source = 'import os\nX = 1\n\n\n' + REPEATED

   assert PythonRepeatedFixtureLiteralFixer.fixed_source( source, ast.parse( source ) ) == (
      'import os\n\n'
      f"REPEATED_PHRASE_HERE = '{ PHRASE }'\n\n"
      'X = 1\n\n\n'
      'def f() -> None:\n'
      '   a = REPEATED_PHRASE_HERE\n'
      '   b = REPEATED_PHRASE_HERE\n' )


def Test_LiteralEdits_TestRepeatedPhrase_ExpectReplacementEdits() -> None:
   tree = ast.parse( REPEATED )

   edits = PythonRepeatedFixtureLiteralFixer.literal_edits(
      REPEATED,
      tree,
      PythonFixtureLiteralCollector.group_fixture_literals( tree ),
      PythonRepeatedFixturePlan.repeated_fixture_plan( tree ) )

   assert edits == [
      SourceEdit( 24, 24 + len( PHRASE ) + 2, 'REPEATED_PHRASE_HERE' ),
      SourceEdit( 54, 54 + len( PHRASE ) + 2, 'REPEATED_PHRASE_HERE' ) ]


def Test_LiteralEdits_TestLateKeeper_ExpectKeeperRemovalEdit() -> None:
   tree = ast.parse( LATE_KEEPER )

   edits = PythonRepeatedFixtureLiteralFixer.literal_edits(
      LATE_KEEPER,
      tree,
      PythonFixtureLiteralCollector.group_fixture_literals( tree ),
      PythonRepeatedFixturePlan.repeated_fixture_plan( tree ) )

   assert SourceEdit( len( LATE_KEEPER ) - len( PHRASE ) - len( 'PHRASE = \'\'\n' ), len( LATE_KEEPER ), '' ) in edits


def Test_ReplacementEdit_TestLiteral_ExpectNameReplacement() -> None:
   tree = ast.parse( REPEATED )
   node = PythonFixtureLiteralCollector.fixture_literals( tree )[ 0 ]

   edit = PythonRepeatedFixtureLiteralFixer.replacement_edit(
      REPEATED,
      PythonFixtureLiteralSource.line_starts( REPEATED ),
      node,
      'PHRASE' )

   assert edit == SourceEdit( 24, 24 + len( PHRASE ) + 2, 'PHRASE' )


def Test_KeeperMoves_TestNoKeeper_ExpectFalse() -> None:
   tree = ast.parse( REPEATED )
   entry = PythonRepeatedFixturePlan.repeated_fixture_plan( tree )[ PHRASE ]

   assert PythonRepeatedFixtureLiteralFixer.keeper_moves(
      tree,
      entry,
      PythonFixtureLiteralCollector.fixture_literals( tree ) ) == False


def Test_KeeperMoves_TestLateKeeper_ExpectTrue() -> None:
   tree = ast.parse( LATE_KEEPER )
   entry = PythonRepeatedFixturePlan.repeated_fixture_plan( tree )[ PHRASE ]

   assert PythonRepeatedFixtureLiteralFixer.keeper_moves(
      tree,
      entry,
      PythonFixtureLiteralCollector.fixture_literals( tree ) ) == True


def Test_KeeperMoves_TestExistingKeeper_ExpectFalse() -> None:
   tree = ast.parse( EXISTING_KEEPER )
   entry = PythonRepeatedFixturePlan.repeated_fixture_plan( tree )[ PHRASE ]

   assert PythonRepeatedFixtureLiteralFixer.keeper_moves(
      tree,
      entry,
      PythonFixtureLiteralCollector.fixture_literals( tree ) ) == False


def Test_InsertedDefinitions_TestRepeatedPhrase_ExpectNewConstant() -> None:
   tree = ast.parse( REPEATED )

   assert PythonRepeatedFixtureLiteralFixer.inserted_definitions(
      REPEATED,
      tree,
      PythonFixtureLiteralCollector.group_fixture_literals( tree ),
      PythonRepeatedFixturePlan.repeated_fixture_plan( tree ) ) == [ f"REPEATED_PHRASE_HERE = '{ PHRASE }'" ]


def Test_InsertedDefinitions_TestLateKeeper_ExpectMovedKeeper() -> None:
   tree = ast.parse( LATE_KEEPER )

   assert PythonRepeatedFixtureLiteralFixer.inserted_definitions(
      LATE_KEEPER,
      tree,
      PythonFixtureLiteralCollector.group_fixture_literals( tree ),
      PythonRepeatedFixturePlan.repeated_fixture_plan( tree ) ) == [ f"PHRASE = '{ PHRASE }'" ]


def Test_InsertedDefinitions_TestExistingKeeper_ExpectNothingInserted() -> None:
   tree = ast.parse( EXISTING_KEEPER )

   assert PythonRepeatedFixtureLiteralFixer.inserted_definitions(
      EXISTING_KEEPER,
      tree,
      PythonFixtureLiteralCollector.group_fixture_literals( tree ),
      PythonRepeatedFixturePlan.repeated_fixture_plan( tree ) ) == []


def Test_InsertedDefinitions_TestMixedPhrases_ExpectOnlyRepeatedPhrase() -> None:
   source = f"X = 'Solo phrase here'\n\n\ndef f() -> None:\n   a = '{ PHRASE }'\n   b = '{ PHRASE }'\n"
   tree = ast.parse( source )

   assert PythonRepeatedFixtureLiteralFixer.inserted_definitions(
      source,
      tree,
      PythonFixtureLiteralCollector.group_fixture_literals( tree ),
      PythonRepeatedFixturePlan.repeated_fixture_plan( tree ) ) == [ f"REPEATED_PHRASE_HERE = '{ PHRASE }'" ]


def Test_EditsOverlap_TestSeparateEdits_ExpectFalse() -> None:
   assert PythonRepeatedFixtureLiteralFixer.edits_overlap(
      [ SourceEdit( 0, 2, '' ), SourceEdit( 2, 4, '' ) ] ) == False


def Test_EditsOverlap_TestOverlappingEdits_ExpectTrue() -> None:
   assert PythonRepeatedFixtureLiteralFixer.edits_overlap(
      [ SourceEdit( 0, 3, '' ), SourceEdit( 2, 4, '' ) ] ) == True


def Test_ApplyEdits_TestTwoEdits_ExpectBothApplied() -> None:
   assert PythonRepeatedFixtureLiteralFixer.apply_edits(
      'abcdef',
      [ SourceEdit( 1, 2, 'X' ), SourceEdit( 4, 6, '' ) ] ) == 'aXcd'


def Test_InsertDefinitions_TestImports_ExpectDefinitionsAfterImports() -> None:
   source = 'import os\n\n\n' + REPEATED
   tree = ast.parse( source )
   updated = REPEATED

   assert PythonRepeatedFixtureLiteralFixer.insert_definitions(
      'import os\n\n\n' + updated,
      source,
      tree,
      [],
      [ f"REPEATED_PHRASE_HERE = '{ PHRASE }'" ] ) == (
      'import os\n\n'
      f"REPEATED_PHRASE_HERE = '{ PHRASE }'\n\n"
      + updated )


def Test_ShiftBefore_TestEditAfterInsert_ExpectNoShift() -> None:
   assert PythonRepeatedFixtureLiteralFixer.shift_before( [ SourceEdit( 5, 8, 'XY' ) ], 5 ) == 0


def Test_ShiftBefore_TestEditBeforeInsert_ExpectShift() -> None:
   assert PythonRepeatedFixtureLiteralFixer.shift_before( [ SourceEdit( 1, 4, 'XY' ) ], 5 ) == -1


def Test_DefinitionBlock_TestStartOfFile_ExpectTrailingBlankLine() -> None:
   assert PythonRepeatedFixtureLiteralFixer.definition_block(
      REPEATED,
      0,
      [ f"B_NAME = '{ OTHER_PHRASE }'", f"A_NAME = '{ PHRASE }'" ] ) == (
      f"A_NAME = '{ PHRASE }'\n"
      f"B_NAME = '{ OTHER_PHRASE }'\n\n" )


def Test_DefinitionBlock_TestAfterSingleNewline_ExpectLeadingBlankLine() -> None:
   updated = 'X = 1\n' + REPEATED

   assert PythonRepeatedFixtureLiteralFixer.definition_block(
      updated,
      len( 'X = 1\n' ),
      [ f"PHRASE = '{ PHRASE }'" ] ) == f"\nPHRASE = '{ PHRASE }'\n\n"


def Test_DefinitionBlock_TestBeforeBlankLine_ExpectNoTrailingBlankLine() -> None:
   updated = 'import os\n\n\n' + REPEATED

   assert PythonRepeatedFixtureLiteralFixer.definition_block(
      updated,
      len( 'import os\n\n' ),
      [ f"PHRASE = '{ PHRASE }'" ] ) == f"PHRASE = '{ PHRASE }'\n"
