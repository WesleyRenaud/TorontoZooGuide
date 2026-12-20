from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_unit_test_display_clock_style import PythonUnitTestDisplayClockStyle


FILE_NAME = 'sample_tests.py'
ORACLE = 'tests/api/shared/date_values_tests.py'
CLEAN = 'VALUE = \'plain text\'\nCOUNT = 3\n'
DISPLAY_CLOCK_VALUE = ' '.join( [ '9:30', 'AM' ] )
DISPLAY_CLOCK = f"VALUE = 'At { DISPLAY_CLOCK_VALUE }'\n"


def _path( tmp_path: Path ) -> Path:
   return tmp_path / FILE_NAME


def _oracle_path() -> Path:
   return HouseStyleViolationReporter.ROOT / ORACLE


def Test_CheckDisplayClocks_TestDisplayClock_ExpectClockViolation( tmp_path: Path ) -> None:
   path = _path( tmp_path )

   assert PythonUnitTestDisplayClockStyle.check_display_clocks(
      path,
      ast.parse( DISPLAY_CLOCK ) ) == [
      AppStringProvider.format(
         'lint.messages.handwrittenDisplayClock',
         path=path.as_posix(),
         line=1,
         value=repr( DISPLAY_CLOCK_VALUE ),
         helper='DateValues.display_time_string' ),
   ]


def Test_CheckDisplayClocks_TestCleanSource_ExpectNoViolations( tmp_path: Path ) -> None:
   assert PythonUnitTestDisplayClockStyle.check_display_clocks(
      _path( tmp_path ),
      ast.parse( CLEAN ) ) == []


def Test_CheckDisplayClocks_TestOracleFile_ExpectNoViolations() -> None:
   assert PythonUnitTestDisplayClockStyle.check_display_clocks(
      _oracle_path(),
      ast.parse( DISPLAY_CLOCK ) ) == []
