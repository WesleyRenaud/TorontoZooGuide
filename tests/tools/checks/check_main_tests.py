from __future__ import annotations

import argparse
from collections.abc import Callable
from datetime import date
from pathlib import Path

import pytest

from tools.checks.animal_temporary_off_display_extension_checker import AnimalTemporaryOffDisplayExtensionChecker as CHECKER
from tools.checks.check_exit_code import CheckExitCode
from tools.checks.check_main import CheckMain

Check = Callable[ [ type[ CHECKER ], Path, date ], int ]


def _database( tmp_path: Path ) -> Path:
   database = tmp_path / 'animals.db'
   database.write_bytes( b'' )
   return database


def _install(
      monkeypatch: pytest.MonkeyPatch,
      database: Path,
      check: Check ) -> None:
   def parse_args( cls: type[ CHECKER ] ) -> argparse.Namespace:
      return argparse.Namespace( database=database )

   monkeypatch.setattr( CHECKER, 'parse_args', classmethod( parse_args ) )
   monkeypatch.setattr( CHECKER, 'check_schedules', classmethod( check ) )


def _raise_down( cls: type[ CHECKER ], database: Path, today: date ) -> int:
   raise RuntimeError( 'down' )


def _report( count: int ) -> Check:
   def check( cls: type[ CHECKER ], database: Path, today: date ) -> int:
      return count

   return check


def Test_Run_TestMissingDatabase_ExpectCouldNotFinish(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   monkeypatch.setattr(
      'sys.argv',
      [ 'checker', '--database', str( tmp_path / 'missing.db' ) ],
   )

   assert CheckMain.run( CHECKER.check_schedules ) == CheckExitCode.COULD_NOT_FINISH
   assert capsys.readouterr().err != ''


def Test_Run_TestRuntimeError_ExpectCouldNotFinish(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   _install( monkeypatch, _database( tmp_path ), _raise_down )

   assert CheckMain.run( CHECKER.check_schedules ) == CheckExitCode.COULD_NOT_FINISH
   assert 'down' in capsys.readouterr().err


def Test_Run_TestIssues_ExpectDifferences(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   _install( monkeypatch, _database( tmp_path ), _report( 1 ) )

   assert CheckMain.run( CHECKER.check_schedules ) == CheckExitCode.DIFFERENCES
   assert capsys.readouterr().err == ''


def Test_Run_TestNoIssues_ExpectClear(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   _install( monkeypatch, _database( tmp_path ), _report( 0 ) )

   assert CheckMain.run( CHECKER.check_schedules ) == CheckExitCode.CLEAR
   assert capsys.readouterr().err == ''
