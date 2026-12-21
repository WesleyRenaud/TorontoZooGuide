from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_unit_test_time_key_style import PythonUnitTestTimeKeyStyle


FILE_NAME = 'sample_tests.py'
ORACLE = 'tests/api/shared/date_values_tests.py'
TIME_KEY_VALUE = ':'.join( [ '09', '30' ] )
TIME_KEY = f"VALUE = '{ TIME_KEY_VALUE }'\n"


def _path( tmp_path: Path ) -> Path:
   return tmp_path / FILE_NAME


def _oracle_path() -> Path:
   return HouseStyleViolationReporter.ROOT / ORACLE


def Test_CheckTimeKeys_TestTimeKey_ExpectTimeKeyViolation( tmp_path: Path ) -> None:
   path = _path( tmp_path )

   assert PythonUnitTestTimeKeyStyle.check_time_keys(
      path,
      ast.parse( TIME_KEY ) ) == [
      AppStringProvider.format(
         'lint.messages.handwrittenTimeKey',
         path=path.as_posix(),
         line=1,
         value=repr( TIME_KEY_VALUE ),
         helper='DateValues.time_key_string' ),
   ]


def Test_CheckTimeKeys_TestOracleFile_ExpectNoViolations() -> None:
   assert PythonUnitTestTimeKeyStyle.check_time_keys(
      _oracle_path(),
      ast.parse( TIME_KEY ) ) == []
