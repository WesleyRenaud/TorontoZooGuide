from __future__ import annotations

from pathlib import Path

import pytest

from api.app_string_provider import AppStringProvider
from tools.lint.constant_definition import ConstantDefinition
from tools.lint.python_no_unused_constants import PythonNoUnusedConstants


def _write( root: Path, relative_path: str, source: str ) -> Path:
   path = root / relative_path
   path.parent.mkdir( parents=True, exist_ok=True )
   path.write_text( source )
   return path


def _unused_message( path: str, line: int, name: str ) -> str:
   return AppStringProvider.format(
      'lint.messages.unusedClass',
      path=path,
      line=line,
      name=name )


def Test_UnusedConstantMessage_TestConstant_ExpectUnusedClassMessage() -> None:
   definition = ConstantDefinition(
      PythonNoUnusedConstants.ROOT / 'api' / 'zoo.py',
      4,
      'OPENING_HOUR' )

   assert PythonNoUnusedConstants.unused_constant_message( definition ) == _unused_message(
      'api/zoo.py',
      4,
      'OPENING_HOUR' )


def Test_CollectViolations_TestUnusedClassConstant_ExpectViolation(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonNoUnusedConstants, 'ROOT', tmp_path )
   _write(
      tmp_path,
      'api/zoo.py',
      'class Zoo():\n   OPENING_HOUR = 9\n   CLOSING_HOUR = 17\n\n\nprint( Zoo.CLOSING_HOUR )\n' )

   assert PythonNoUnusedConstants.collect_violations() == [
      _unused_message( 'api/zoo.py', 2, 'OPENING_HOUR' ),
   ]


def Test_CollectViolations_TestImportedConstant_ExpectNoViolation(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonNoUnusedConstants, 'ROOT', tmp_path )
   _write( tmp_path, 'api/zoo.py', 'class Zoo():\n   OPENING_HOUR = 9\n' )
   _write( tmp_path, 'api/hours.py', 'from api.zoo import OPENING_HOUR\n\nprint( OPENING_HOUR )\n' )

   assert PythonNoUnusedConstants.collect_violations() == []


def Test_CollectViolations_TestEnumMembers_ExpectNoViolation(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonNoUnusedConstants, 'ROOT', tmp_path )
   _write(
      tmp_path,
      'api/side.py',
      'from enum import Enum, IntEnum, StrEnum\n\n\nclass Side( str, Enum ):\n   NORTH = \'north\'\n\n\nclass Rank( IntEnum ):\n   FIRST = 1\n\n\nclass Token( StrEnum ):\n   BRAND = \'brand\'\n' )

   assert PythonNoUnusedConstants.collect_violations() == []


def Test_CollectViolations_TestTestOnlyUse_ExpectViolation(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonNoUnusedConstants, 'ROOT', tmp_path )
   _write( tmp_path, 'api/zoo.py', 'class Zoo():\n   OPENING_HOUR = 9\n' )
   _write( tmp_path, 'tests/zoo_tests.py', 'from api.zoo import OPENING_HOUR\n\nprint( OPENING_HOUR )\n' )

   assert PythonNoUnusedConstants.collect_violations() == [
      _unused_message( 'api/zoo.py', 2, 'OPENING_HOUR' ),
   ]


def Test_CollectViolations_TestFunctionLocalConstant_ExpectNoViolation(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( PythonNoUnusedConstants, 'ROOT', tmp_path )
   _write(
      tmp_path,
      'api/zoo.py',
      'def opening_hour() -> int:\n   OPENING_HOUR = 9\n   return OPENING_HOUR\n' )

   assert PythonNoUnusedConstants.collect_violations() == []


def Test_ReportViolations_TestNoViolations_ExpectSuccess(
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   assert PythonNoUnusedConstants.report_violations( [] ) == 0
   assert capsys.readouterr().out == ''


def Test_ReportViolations_TestViolations_ExpectFailureAndReport(
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   assert PythonNoUnusedConstants.report_violations( [ 'first', 'second' ] ) == 1
   assert capsys.readouterr().out.splitlines() == [
      'first',
      'second',
      '',
      AppStringProvider.format(
         'lint.messages.foundUnusedConstants',
         count=2 ).strip(),
   ]


def Test_Main_TestProject_ExpectSuccess(
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   assert PythonNoUnusedConstants.main() == 0
   assert capsys.readouterr().out == ''


def Test_Main_TestTemporaryProjectWithUnusedConstant_ExpectFailureAndReport(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   monkeypatch.setattr( PythonNoUnusedConstants, 'ROOT', tmp_path )
   _write( tmp_path, 'api/zoo.py', 'class Zoo():\n   OPENING_HOUR = 9\n' )

   assert PythonNoUnusedConstants.main() == 1
   assert capsys.readouterr().out.splitlines() == [
      _unused_message( 'api/zoo.py', 2, 'OPENING_HOUR' ),
      '',
      AppStringProvider.format(
         'lint.messages.foundUnusedConstants',
         count=1 ).strip(),
   ]
