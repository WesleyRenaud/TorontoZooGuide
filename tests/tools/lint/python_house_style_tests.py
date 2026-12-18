from __future__ import annotations

from pathlib import Path

import pytest

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_house_style import PythonHouseStyle

FILE_NAME = 'sample.py'
TWO_BLANK_LINES = 2
CLEAN_SOURCE = 'def f( a: int ) -> int:\n   return a\n'
MIXED_VIOLATIONS = 'class A():\n   def a( self ):\n      pass\n\n   def b( self ) -> None:\n      x = (1)\n'
SYNTAX_ERROR_SOURCE = 'def broken( a: int ) -> None\n   x = (1)\n'
CACHE_DIRECTORY = '__pycache__'
EXCLUDED_PATTERN = 'scripts/*.py'


def _write( tmp_path: Path, source: str ) -> Path:
   path = tmp_path / FILE_NAME
   path.write_text( source )
   return path


def _check(
      tmp_path: Path,
      source: str,
      enforce_typing: bool ) -> list[ HouseStyleViolation ]:
   return PythonHouseStyle.check_file(
      _write( tmp_path, source ),
      TWO_BLANK_LINES,
      enforce_typing )


def Test_CheckFile_TestCleanSource_ExpectNoViolations( tmp_path: Path ) -> None:
   assert _check( tmp_path, CLEAN_SOURCE, True ) == []


def Test_CheckFile_TestMixedViolations_ExpectRuleOrder( tmp_path: Path ) -> None:
   violations = _check( tmp_path, MIXED_VIOLATIONS, True )

   assert [ v.message for v in violations ] == [
      AppStringProvider.format(
         'lint.messages.methodSpacing',
         expected=TWO_BLANK_LINES,
         found=1 ),
      AppStringProvider.format(
         'lint.messages.missingReturnType',
         name='a' ),
      AppStringProvider.format(
         'lint.messages.missingSpaceAfter',
         token='(' ),
      AppStringProvider.format(
         'lint.messages.missingSpaceBefore',
         token=')' ),
   ]


def Test_CheckFile_TestTypingDisabled_ExpectNoTypingViolations( tmp_path: Path ) -> None:
   violations = _check( tmp_path, MIXED_VIOLATIONS, False )

   assert AppStringProvider.format(
      'lint.messages.missingReturnType',
      name='a' ) not in [ v.message for v in violations ]
   assert len( violations ) == 3


def Test_CheckFile_TestSyntaxError_ExpectSpacingViolationsOnly( tmp_path: Path ) -> None:
   violations = _check( tmp_path, SYNTAX_ERROR_SOURCE, True )

   assert [ v.message for v in violations ] == [
      AppStringProvider.format(
         'lint.messages.missingSpaceAfter',
         token='(' ),
      AppStringProvider.format(
         'lint.messages.missingSpaceBefore',
         token=')' ),
   ]


def Test_IsExcludedPath_TestCacheDirectory_ExpectExcluded() -> None:
   path = PythonHouseStyle.ROOT / 'api' / CACHE_DIRECTORY / FILE_NAME

   assert PythonHouseStyle.is_excluded_path( path, [] ) == True


def Test_IsExcludedPath_TestMatchingPattern_ExpectExcluded() -> None:
   path = PythonHouseStyle.ROOT / 'scripts' / FILE_NAME

   assert PythonHouseStyle.is_excluded_path( path, [ EXCLUDED_PATTERN ] ) == True


def Test_IsExcludedPath_TestSourceFile_ExpectNotExcluded() -> None:
   path = PythonHouseStyle.ROOT / 'api' / FILE_NAME

   assert PythonHouseStyle.is_excluded_path( path, [ EXCLUDED_PATTERN ] ) == False


def Test_LoadStyleConfig_TestProjectConfig_ExpectStyleSettings() -> None:
   config = PythonHouseStyle.load_style_config()

   assert config[ 'blank_lines_between_methods' ] == TWO_BLANK_LINES
   assert config[ 'enforce_typing' ] == True


def Test_Main_TestCleanProject_ExpectSuccess(
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   assert PythonHouseStyle.main() == 0
   assert capsys.readouterr().out == ''


def Test_Main_TestViolation_ExpectFailureAndReport(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   path = _write( tmp_path, MIXED_VIOLATIONS )
   violation = HouseStyleViolation(
      path.as_posix(),
      1,
      1,
      AppStringProvider.format(
         'lint.messages.missingSpaceAfter',
         token='(' ) )
   monkeypatch.setattr(
      PythonHouseStyle,
      'ROOT',
      tmp_path,
   )
   monkeypatch.setattr(
      HouseStyleViolationReporter,
      'ROOT',
      tmp_path,
   )
   monkeypatch.setattr(
      PythonHouseStyle,
      'check_file',
      classmethod( lambda cls, path, blank_lines, enforce_typing: [ violation ] ),
   )

   assert PythonHouseStyle.main() == 1

   output = capsys.readouterr().out
   assert AppStringProvider.format(
      'lint.messages.location',
      path=violation.path,
      line=violation.line,
      column=violation.column,
      message=violation.message ) in output
   assert AppStringProvider.format(
      'lint.messages.foundHouseStyleViolations',
      count=1 ) in output
