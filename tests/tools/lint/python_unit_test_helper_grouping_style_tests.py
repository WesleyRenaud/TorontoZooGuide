from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.python_unit_test_helper_grouping_style import PythonUnitTestHelperGroupingStyle


def _path( tmp_path: Path ) -> Path:
   return tmp_path / 'sample_tests.py'


def _function( source: str ) -> ast.FunctionDef:
   node = ast.parse( source ).body[ -1 ]
   return node


def Test_IsTestSetupDefinition_TestPrivateHelper_ExpectTrue() -> None:
   node = _function( 'def Test_A_TestB_ExpectC() -> None:\n   pass\n\n\ndef _helper() -> None:\n   pass\n' )

   assert PythonUnitTestHelperGroupingStyle.is_test_setup_definition( node ) == True


def Test_IsTestSetupDefinition_TestFixture_ExpectTrue() -> None:
   node = _function( 'def Test_A_TestB_ExpectC() -> None:\n   pass\n\n\n@pytest.fixture\ndef sample() -> None:\n   pass\n' )

   assert PythonUnitTestHelperGroupingStyle.is_test_setup_definition( node ) == True


def Test_IsTestSetupDefinition_TestPublicHelper_ExpectFalse() -> None:
   node = ast.parse( 'def Test_A_TestB_ExpectC() -> None:\n   pass\n\n\ndef helper() -> None:\n   pass\n\n\nclass Later():\n   pass\n\n\ndef Test_D_TestE_ExpectF() -> None:\n   pass\n' ).body[ 1 ]

   assert PythonUnitTestHelperGroupingStyle.is_test_setup_definition( node ) == False


def Test_IsTestSetupDefinition_TestTestFunction_ExpectFalse() -> None:
   node = _function( 'def Test_Thing_TestCase_ExpectResult() -> None:\n   pass\n' )

   assert PythonUnitTestHelperGroupingStyle.is_test_setup_definition( node ) == False


def Test_IsTestSetupDefinition_TestClassDefinition_ExpectTrue() -> None:
   node = ast.parse( 'def Test_A_TestB_ExpectC() -> None:\n   pass\n\n\ndef helper() -> None:\n   pass\n\n\nclass Later():\n   pass\n\n\ndef Test_D_TestE_ExpectF() -> None:\n   pass\n' ).body[ 2 ]

   assert PythonUnitTestHelperGroupingStyle.is_test_setup_definition( node ) == True


def Test_IsTestSetupDefinition_TestAssignment_ExpectTrue() -> None:
   node = ast.parse( 'VALUE = 1\nOTHER: int = 2\n' ).body[ 0 ]

   assert PythonUnitTestHelperGroupingStyle.is_test_setup_definition( node ) == True


def Test_IsTestSetupDefinition_TestAnnotatedAssignment_ExpectTrue() -> None:
   node = ast.parse( 'VALUE = 1\nOTHER: int = 2\n' ).body[ 1 ]

   assert PythonUnitTestHelperGroupingStyle.is_test_setup_definition( node ) == True


def Test_IsTestSetupDefinition_TestImport_ExpectFalse() -> None:
   node = ast.parse( 'import os' ).body[ 0 ]

   assert PythonUnitTestHelperGroupingStyle.is_test_setup_definition( node ) == False


def Test_CheckHelperGrouping_TestHelpersBeforeTests_ExpectNoViolations( tmp_path: Path ) -> None:
   source = 'def _helper() -> None:\n   pass\n\n\ndef Test_A_TestB_ExpectC() -> None:\n   pass\n'

   assert PythonUnitTestHelperGroupingStyle.check_helper_grouping(
      _path( tmp_path ),
      ast.parse( source ) ) == []


def Test_CheckHelperGrouping_TestLateHelpers_ExpectGroupingViolations( tmp_path: Path ) -> None:
   source = 'def Test_A_TestB_ExpectC() -> None:\n   pass\n\n\ndef _helper() -> None:\n   pass\n\n\n@pytest.fixture\ndef sample() -> None:\n   pass\n'
   path = _path( tmp_path )

   assert PythonUnitTestHelperGroupingStyle.check_helper_grouping( path, ast.parse( source ) ) == [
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
   source = 'def Test_A_TestB_ExpectC() -> None:\n   pass\n\n\ndef helper() -> None:\n   pass\n\n\nclass Later():\n   pass\n\n\ndef Test_D_TestE_ExpectF() -> None:\n   pass\n'

   assert PythonUnitTestHelperGroupingStyle.check_helper_grouping(
      _path( tmp_path ),
      ast.parse( source ) ) == []


def Test_CheckHelperGrouping_TestLaterTest_ExpectNoViolations( tmp_path: Path ) -> None:
   source = 'def Test_A_TestB_ExpectC() -> None:\n   pass\n\n\ndef Test_D_TestE_ExpectF() -> None:\n   pass\n'

   assert PythonUnitTestHelperGroupingStyle.check_helper_grouping(
      _path( tmp_path ),
      ast.parse( source ) ) == []
