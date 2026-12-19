from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.python_unit_test_layout_style import PythonUnitTestLayoutStyle

FILE_NAME = 'sample_tests.py'
VALID_NAMES = 'def Test_Thing_TestCase_ExpectResult() -> None:\n   pass\n'
BAD_NAME = 'def Test_BadName() -> None:\n   pass\n'
PARAMETRIZED_SHORT = '@pytest.mark.parametrize( \'x\', [ 1 ] )\ndef Test_Thing( x: int ) -> None:\n   pass\n'
PARAMETRIZED_ATTRIBUTE = '@pytest.mark.parametrize\ndef Test_Thing( x: int ) -> None:\n   pass\n'
UNPARAMETRIZED_SHORT = 'def Test_Thing( x: int ) -> None:\n   pass\n'
TWO_BLANK_LINES = 'def Test_A_TestB_ExpectC() -> None:\n   pass\n\n\ndef Test_D_TestE_ExpectF() -> None:\n   pass\n'
ONE_BLANK_LINE = 'def Test_A_TestB_ExpectC() -> None:\n   pass\n\ndef Test_D_TestE_ExpectF() -> None:\n   pass\n'
DECORATED_TEST = 'def Test_A_TestB_ExpectC() -> None:\n   pass\n\n\n@pytest.mark.parametrize( \'x\', [ 1 ] )\ndef Test_D_TestE_ExpectF( x: int ) -> None:\n   pass\n'
GROUPED = 'def _helper() -> None:\n   pass\n\n\ndef Test_A_TestB_ExpectC() -> None:\n   pass\n'
LATE_HELPER = 'def Test_A_TestB_ExpectC() -> None:\n   pass\n\n\ndef _helper() -> None:\n   pass\n'
LATE_FIXTURE = 'def Test_A_TestB_ExpectC() -> None:\n   pass\n\n\n@pytest.fixture\ndef sample() -> None:\n   pass\n'
LATE_PUBLIC = 'def Test_A_TestB_ExpectC() -> None:\n   pass\n\n\ndef helper() -> None:\n   pass\n\n\nclass Later():\n   pass\n\n\ndef Test_D_TestE_ExpectF() -> None:\n   pass\n'
LATE_TEST = 'def Test_A_TestB_ExpectC() -> None:\n   pass\n\n\ndef Test_D_TestE_ExpectF() -> None:\n   pass\n'


def _path( tmp_path: Path ) -> Path:
   return tmp_path / FILE_NAME


def _function( source: str ) -> ast.FunctionDef:
   node = ast.parse( source ).body[ -1 ]
   assert isinstance( node, ast.FunctionDef )
   return node


def Test_HasParametrizeDecorator_TestCallDecorator_ExpectTrue() -> None:
   assert PythonUnitTestLayoutStyle.has_parametrize_decorator( _function( PARAMETRIZED_SHORT ) ) == True


def Test_HasParametrizeDecorator_TestAttributeDecorator_ExpectTrue() -> None:
   assert PythonUnitTestLayoutStyle.has_parametrize_decorator( _function( PARAMETRIZED_ATTRIBUTE ) ) == True


def Test_HasParametrizeDecorator_TestNoDecorator_ExpectFalse() -> None:
   assert PythonUnitTestLayoutStyle.has_parametrize_decorator( _function( VALID_NAMES ) ) == False


def Test_HasFixtureDecorator_TestFixtureDecorator_ExpectTrue() -> None:
   assert PythonUnitTestLayoutStyle.has_fixture_decorator( _function( LATE_FIXTURE ) ) == True


def Test_HasFixtureDecorator_TestNoDecorator_ExpectFalse() -> None:
   assert PythonUnitTestLayoutStyle.has_fixture_decorator( _function( LATE_HELPER ) ) == False


def Test_IsTestSetupDefinition_TestPrivateHelper_ExpectTrue() -> None:
   assert PythonUnitTestLayoutStyle.is_test_setup_definition( _function( LATE_HELPER ) ) == True


def Test_IsTestSetupDefinition_TestFixture_ExpectTrue() -> None:
   assert PythonUnitTestLayoutStyle.is_test_setup_definition( _function( LATE_FIXTURE ) ) == True


def Test_IsTestSetupDefinition_TestPublicHelper_ExpectFalse() -> None:
   node = ast.parse( LATE_PUBLIC ).body[ 1 ]

   assert PythonUnitTestLayoutStyle.is_test_setup_definition( node ) == False


def Test_IsTestSetupDefinition_TestTestFunction_ExpectFalse() -> None:
   assert PythonUnitTestLayoutStyle.is_test_setup_definition( _function( VALID_NAMES ) ) == False


def Test_IsTestSetupDefinition_TestClassDefinition_ExpectTrue() -> None:
   node = ast.parse( LATE_PUBLIC ).body[ 2 ]

   assert PythonUnitTestLayoutStyle.is_test_setup_definition( node ) == True


def Test_IsTestSetupDefinition_TestImport_ExpectFalse() -> None:
   node = ast.parse( 'import os' ).body[ 0 ]

   assert PythonUnitTestLayoutStyle.is_test_setup_definition( node ) == False


def Test_CheckTestFunctionNames_TestValidNames_ExpectNoViolations( tmp_path: Path ) -> None:
   source = VALID_NAMES + '\n\n' + PARAMETRIZED_SHORT

   assert PythonUnitTestLayoutStyle.check_test_function_names(
      _path( tmp_path ),
      ast.parse( source ) ) == []


def Test_CheckTestFunctionNames_TestBadNames_ExpectNameViolations( tmp_path: Path ) -> None:
   source = BAD_NAME + '\n\n' + UNPARAMETRIZED_SHORT
   path = _path( tmp_path )

   assert PythonUnitTestLayoutStyle.check_test_function_names( path, ast.parse( source ) ) == [
      AppStringProvider.format(
         'lint.messages.pythonTestName',
         path=path.as_posix(),
         line=1,
         name='Test_BadName' ),
      AppStringProvider.format(
         'lint.messages.pythonTestName',
         path=path.as_posix(),
         line=5,
         name='Test_Thing' ),
   ]


def Test_TestDefinitionStartLine_TestDecoratedTest_ExpectDecoratorLine() -> None:
   assert PythonUnitTestLayoutStyle.test_definition_start_line( _function( PARAMETRIZED_SHORT ) ) == 1


def Test_TestDefinitionStartLine_TestPlainTest_ExpectDefinitionLine() -> None:
   assert PythonUnitTestLayoutStyle.test_definition_start_line( _function( VALID_NAMES ) ) == 1


def Test_CheckTestSpacing_TestTwoBlankLines_ExpectNoViolations( tmp_path: Path ) -> None:
   assert PythonUnitTestLayoutStyle.check_test_spacing(
      _path( tmp_path ),
      TWO_BLANK_LINES,
      ast.parse( TWO_BLANK_LINES ) ) == []


def Test_CheckTestSpacing_TestDecoratedTest_ExpectNoViolations( tmp_path: Path ) -> None:
   assert PythonUnitTestLayoutStyle.check_test_spacing(
      _path( tmp_path ),
      DECORATED_TEST,
      ast.parse( DECORATED_TEST ) ) == []


def Test_CheckTestSpacing_TestOneBlankLine_ExpectSpacingViolation( tmp_path: Path ) -> None:
   path = _path( tmp_path )

   assert PythonUnitTestLayoutStyle.check_test_spacing(
      path,
      ONE_BLANK_LINE,
      ast.parse( ONE_BLANK_LINE ) ) == [
      AppStringProvider.format(
         'lint.messages.blankLinesBetweenTests',
         path=path.as_posix(),
         line=4,
         count=1 ),
   ]


def Test_CheckHelperGrouping_TestHelpersBeforeTests_ExpectNoViolations( tmp_path: Path ) -> None:
   assert PythonUnitTestLayoutStyle.check_helper_grouping(
      _path( tmp_path ),
      ast.parse( GROUPED ) ) == []


def Test_CheckHelperGrouping_TestLateHelpers_ExpectGroupingViolations( tmp_path: Path ) -> None:
   source = LATE_HELPER + '\n\n' + LATE_FIXTURE.split( '\n\n\n', 1 )[ 1 ]
   path = _path( tmp_path )

   assert PythonUnitTestLayoutStyle.check_helper_grouping( path, ast.parse( source ) ) == [
      AppStringProvider.format(
         'lint.messages.helperBeforeTests',
         path=path.as_posix(),
         line=5,
         kind='helper',
         name='_helper' ),
      AppStringProvider.format(
         'lint.messages.helperBeforeTests',
         path=path.as_posix(),
         line=10,
         kind='fixture',
         name='sample' ),
   ]


def Test_CheckHelperGrouping_TestLatePublicDefinitions_ExpectNoViolations( tmp_path: Path ) -> None:
   assert PythonUnitTestLayoutStyle.check_helper_grouping(
      _path( tmp_path ),
      ast.parse( LATE_PUBLIC ) ) == []


def Test_CheckHelperGrouping_TestLaterTest_ExpectNoViolations( tmp_path: Path ) -> None:
   assert PythonUnitTestLayoutStyle.check_helper_grouping(
      _path( tmp_path ),
      ast.parse( LATE_TEST ) ) == []
