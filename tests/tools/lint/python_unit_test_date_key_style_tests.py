from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_unit_test_date_key_style import PythonUnitTestDateKeyStyle


FILE_NAME = 'sample_tests.py'
ORACLE = 'tests/api/shared/date_values_tests.py'
DATE_KEY_VALUE = '-'.join( [ '2026', '06', '15' ] )
INVALID_DATE_KEY_VALUE = '-'.join( [ '2026', '02', '30' ] )
DATE_KEY = f"VALUE = '{ DATE_KEY_VALUE }'\n"
INVALID_DATE_KEY = f"VALUE = '{ INVALID_DATE_KEY_VALUE }'\n"


def _path( tmp_path: Path ) -> Path:
   return tmp_path / FILE_NAME


def _oracle_path() -> Path:
   return HouseStyleViolationReporter.ROOT / ORACLE


def Test_DateKeyIsReal_TestRealDate_ExpectTrue() -> None:
   assert PythonUnitTestDateKeyStyle.date_key_is_real( DATE_KEY_VALUE ) == True


def Test_DateKeyIsReal_TestImpossibleDate_ExpectFalse() -> None:
   assert PythonUnitTestDateKeyStyle.date_key_is_real( INVALID_DATE_KEY_VALUE ) == False


def Test_CheckDateKeys_TestDateKey_ExpectDateKeyViolation( tmp_path: Path ) -> None:
   path = _path( tmp_path )

   assert PythonUnitTestDateKeyStyle.check_date_keys(
      path,
      ast.parse( DATE_KEY ) ) == [
      AppStringProvider.format(
         'lint.messages.handwrittenDateKey',
         path=path.as_posix(),
         line=1,
         value=repr( DATE_KEY_VALUE ),
         helper='DateValues.date_key_string' ),
   ]


def Test_CheckDateKeys_TestImpossibleDate_ExpectNoViolations( tmp_path: Path ) -> None:
   assert PythonUnitTestDateKeyStyle.check_date_keys(
      _path( tmp_path ),
      ast.parse( INVALID_DATE_KEY ) ) == []


def Test_CheckDateKeys_TestOracleFile_ExpectNoViolations() -> None:
   assert PythonUnitTestDateKeyStyle.check_date_keys(
      _oracle_path(),
      ast.parse( DATE_KEY ) ) == []
