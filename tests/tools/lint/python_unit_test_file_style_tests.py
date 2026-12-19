from __future__ import annotations

from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.production_prefix import ProductionPrefix
from tools.lint.python_unit_test_file_style import PythonUnitTestFileStyle

API_TEST = 'tests/api/shared/date_values_tests.py'
API_PRODUCTION = 'api/shared/date_values.py'
TOOLS_TEST = 'tests/tools/lint/python_house_style_tests.py'
CHECKS_TEST = 'tests/tools/checks/animal_catalogue_tests.py'
CHECKS_PRODUCTION = 'tools/checks/animal_catalogue.py'
SCRIPT_TEST = 'tests/scripts/sample_tests.py'
BAD_SUFFIX = 'tests/api/shared/BadName.py'
MISSING_PRODUCTION = 'tests/api/shared/no_such_module_tests.py'
MISSING_PRODUCTION_FILE = 'api/shared/no_such_module.py'
CONFTEST = 'tests/api/conftest.py'
INIT = 'tests/api/__init__.py'


def _path( relative_path: str ) -> Path:
   return HouseStyleViolationReporter.ROOT / relative_path


def Test_ProductionPrefix_TestApiTest_ExpectApiPrefix() -> None:
   assert PythonUnitTestFileStyle.production_prefix( _path( API_TEST ) ) == ProductionPrefix(
      'tests/api/',
      'api' )


def Test_ProductionPrefix_TestChecksTest_ExpectChecksPrefix() -> None:
   assert PythonUnitTestFileStyle.production_prefix( _path( CHECKS_TEST ) ) == ProductionPrefix(
      'tests/tools/checks/',
      'tools/checks' )


def Test_ProductionPrefix_TestToolsTest_ExpectToolsPrefix() -> None:
   assert PythonUnitTestFileStyle.production_prefix( _path( TOOLS_TEST ) ) == ProductionPrefix(
      'tests/tools/',
      'tools' )


def Test_ProductionPrefix_TestScriptTest_ExpectNoPrefix() -> None:
   assert PythonUnitTestFileStyle.production_prefix( _path( SCRIPT_TEST ) ) == None


def Test_ExpectedProductionFile_TestApiTest_ExpectProductionPath() -> None:
   assert PythonUnitTestFileStyle.expected_production_file( _path( API_TEST ) ) == _path( API_PRODUCTION )


def Test_ExpectedProductionFile_TestChecksTest_ExpectProductionPath() -> None:
   assert PythonUnitTestFileStyle.expected_production_file( _path( CHECKS_TEST ) ) == _path( CHECKS_PRODUCTION )


def Test_CheckTestFileNames_TestMatchingTests_ExpectNoViolations() -> None:
   paths = [ _path( API_TEST ), _path( TOOLS_TEST ), _path( CHECKS_TEST ) ]

   assert PythonUnitTestFileStyle.check_test_file_names( paths ) == []


def Test_CheckTestFileNames_TestSupportAndScriptFiles_ExpectNoViolations() -> None:
   paths = [ _path( CONFTEST ), _path( INIT ), _path( SCRIPT_TEST ) ]

   assert PythonUnitTestFileStyle.check_test_file_names( paths ) == []


def Test_CheckTestFileNames_TestBadSuffix_ExpectSuffixViolation() -> None:
   assert PythonUnitTestFileStyle.check_test_file_names( [ _path( BAD_SUFFIX ) ] ) == [
      AppStringProvider.format(
         'lint.messages.testsMustEndWithTestsPy',
         path=BAD_SUFFIX ),
   ]


def Test_CheckTestFileNames_TestMissingProduction_ExpectProductionViolation() -> None:
   assert PythonUnitTestFileStyle.check_test_file_names( [ _path( MISSING_PRODUCTION ) ] ) == [
      AppStringProvider.format(
         'lint.messages.expectedProductionFile',
         path=MISSING_PRODUCTION,
         productionPath=MISSING_PRODUCTION_FILE ),
   ]
