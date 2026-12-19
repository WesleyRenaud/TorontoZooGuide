from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_unit_test_date_literal_style import PythonUnitTestDateLiteralStyle

FILE_NAME = 'sample_tests.py'
ORACLE = 'tests/api/shared/date_values_tests.py'
CLEAN = 'VALUE = \'plain text\'\nCOUNT = 3\n'
DISPLAY_CLOCK_VALUE = ' '.join( [ '9:30', 'AM' ] )
DISPLAY_DATE_VALUE = ' '.join( [ 'June', '15,', '2026' ] )
DATE_KEY_VALUE = '-'.join( [ '2026', '06', '15' ] )
INVALID_DATE_KEY_VALUE = '-'.join( [ '2026', '02', '30' ] )
TIME_KEY_VALUE = ':'.join( [ '09', '30' ] )
DISPLAY_CLOCK = f"VALUE = 'At { DISPLAY_CLOCK_VALUE }'\n"
DISPLAY_DATE = f"VALUE = '{ DISPLAY_DATE_VALUE }'\n"
DATE_KEY = f"VALUE = '{ DATE_KEY_VALUE }'\n"
INVALID_DATE_KEY = f"VALUE = '{ INVALID_DATE_KEY_VALUE }'\n"
TIME_KEY = f"VALUE = '{ TIME_KEY_VALUE }'\n"
MULTILINE = f"VALUE = '''multi\n{ DISPLAY_DATE_VALUE }\n{ DISPLAY_CLOCK_VALUE }\n'''\n"
DOCSTRING = f"def f() -> None:\n   '{ DISPLAY_DATE_VALUE } { DISPLAY_CLOCK_VALUE } { DATE_KEY_VALUE } { TIME_KEY_VALUE }'\n"


def _path( tmp_path: Path ) -> Path:
   return tmp_path / FILE_NAME


def _oracle_path() -> Path:
   return HouseStyleViolationReporter.ROOT / ORACLE


def Test_StringLiterals_TestDocstring_ExpectDocstringSkipped() -> None:
   literals = PythonUnitTestDateLiteralStyle.string_literals( ast.parse( DOCSTRING ) )

   assert literals == []


def Test_DateKeyIsReal_TestRealDate_ExpectTrue() -> None:
   assert PythonUnitTestDateLiteralStyle.date_key_is_real( DATE_KEY_VALUE ) == True


def Test_DateKeyIsReal_TestImpossibleDate_ExpectFalse() -> None:
   assert PythonUnitTestDateLiteralStyle.date_key_is_real( INVALID_DATE_KEY_VALUE ) == False


def Test_CheckDisplayClocks_TestDisplayClock_ExpectClockViolation( tmp_path: Path ) -> None:
   path = _path( tmp_path )

   assert PythonUnitTestDateLiteralStyle.check_display_clocks(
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
   assert PythonUnitTestDateLiteralStyle.check_display_clocks(
      _path( tmp_path ),
      ast.parse( CLEAN ) ) == []


def Test_CheckDisplayClocks_TestOracleFile_ExpectNoViolations() -> None:
   assert PythonUnitTestDateLiteralStyle.check_display_clocks(
      _oracle_path(),
      ast.parse( DISPLAY_CLOCK ) ) == []


def Test_CheckDisplayDates_TestDisplayDate_ExpectDateViolation( tmp_path: Path ) -> None:
   path = _path( tmp_path )

   assert PythonUnitTestDateLiteralStyle.check_display_dates(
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
   violations = PythonUnitTestDateLiteralStyle.check_display_dates(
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
   assert PythonUnitTestDateLiteralStyle.check_display_dates(
      _oracle_path(),
      ast.parse( DISPLAY_DATE ) ) == []


def Test_CheckDateKeys_TestDateKey_ExpectDateKeyViolation( tmp_path: Path ) -> None:
   path = _path( tmp_path )

   assert PythonUnitTestDateLiteralStyle.check_date_keys(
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
   assert PythonUnitTestDateLiteralStyle.check_date_keys(
      _path( tmp_path ),
      ast.parse( INVALID_DATE_KEY ) ) == []


def Test_CheckDateKeys_TestOracleFile_ExpectNoViolations() -> None:
   assert PythonUnitTestDateLiteralStyle.check_date_keys(
      _oracle_path(),
      ast.parse( DATE_KEY ) ) == []


def Test_CheckTimeKeys_TestTimeKey_ExpectTimeKeyViolation( tmp_path: Path ) -> None:
   path = _path( tmp_path )

   assert PythonUnitTestDateLiteralStyle.check_time_keys(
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
   assert PythonUnitTestDateLiteralStyle.check_time_keys(
      _oracle_path(),
      ast.parse( TIME_KEY ) ) == []
