from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_unit_test_display_date_style import PythonUnitTestDisplayDateStyle


FILE_NAME = 'sample_tests.py'
ORACLE = 'tests/api/shared/date_values_tests.py'
DISPLAY_CLOCK_VALUE = ' '.join( [ '9:30', 'AM' ] )
DISPLAY_DATE_VALUE = ' '.join( [ 'June', '15,', '2026' ] )
DISPLAY_DATE = f"VALUE = '{ DISPLAY_DATE_VALUE }'\n"
MULTILINE = f"VALUE = '''multi\n{ DISPLAY_DATE_VALUE }\n{ DISPLAY_CLOCK_VALUE }\n'''\n"


def _path( tmp_path: Path ) -> Path:
   return tmp_path / FILE_NAME


def _oracle_path() -> Path:
   return HouseStyleViolationReporter.ROOT / ORACLE


def Test_CheckDisplayDates_TestDisplayDate_ExpectDateViolation( tmp_path: Path ) -> None:
   path = _path( tmp_path )

   assert PythonUnitTestDisplayDateStyle.check_display_dates(
      path,
      ast.parse( DISPLAY_DATE ) ) == [
      AppStringProvider.format(
         'lint.messages.handwrittenDisplayDate',
         path=path.as_posix(),
         line=1,
         value=repr( DISPLAY_DATE_VALUE ),
         helper='DateValues.display_date_string' ),
   ]


def Test_CheckDisplayDates_TestMultilineString_ExpectMatchLine( tmp_path: Path ) -> None:
   path = _path( tmp_path )
   violations = PythonUnitTestDisplayDateStyle.check_display_dates(
      path,
      ast.parse( MULTILINE ) )

   assert violations == [
      AppStringProvider.format(
         'lint.messages.handwrittenDisplayDate',
         path=path.as_posix(),
         line=2,
         value=repr( DISPLAY_DATE_VALUE ),
         helper='DateValues.display_date_string' ),
   ]


def Test_CheckDisplayDates_TestOracleFile_ExpectNoViolations() -> None:
   assert PythonUnitTestDisplayDateStyle.check_display_dates(
      _oracle_path(),
      ast.parse( DISPLAY_DATE ) ) == []
