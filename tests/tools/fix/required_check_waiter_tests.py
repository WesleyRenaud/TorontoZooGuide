from __future__ import annotations

import json
import types

import pytest

from tools.fix.required_check_waiter import RequiredCheck
from tools.fix.required_check_waiter import RequiredCheckWaiter


def passing_checks() -> list[ RequiredCheck ]:
   return [
      RequiredCheck( name, 'pass' )
      for name in RequiredCheckWaiter.REQUIRED_CHECKS
   ]


def Test_Outcome_TestAllRequiredChecksPassed_ExpectPassed() -> None:
   assert RequiredCheckWaiter.outcome( passing_checks() ) == RequiredCheckWaiter.PASSED


def Test_Outcome_TestMissingRequiredCheck_ExpectPending() -> None:
   checks = passing_checks()[ 1: ]

   assert RequiredCheckWaiter.outcome( checks ) == RequiredCheckWaiter.PENDING


def Test_Outcome_TestFailedRequiredCheck_ExpectFailed() -> None:
   checks = passing_checks()
   checks[ 0 ] = RequiredCheck( checks[ 0 ].name, 'fail' )

   assert RequiredCheckWaiter.outcome( checks ) == RequiredCheckWaiter.FAILED


def Test_Outcome_TestCancelledRequiredCheck_ExpectFailed() -> None:
   checks = passing_checks()
   checks[ 2 ] = RequiredCheck( checks[ 2 ].name, 'cancel' )

   assert RequiredCheckWaiter.outcome( checks ) == RequiredCheckWaiter.FAILED


def Test_ReadChecks_TestEmptyOutput_ExpectNoChecks(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'tools.fix.required_check_waiter.subprocess.run',
      lambda *args, **kwargs: types.SimpleNamespace( stdout='' ),
   )

   assert RequiredCheckWaiter.read_checks( 'branch' ) == []


def Test_ReadChecks_TestJsonOutput_ExpectChecks(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'tools.fix.required_check_waiter.subprocess.run',
      lambda *args, **kwargs: types.SimpleNamespace(
         stdout=json.dumps( [ { 'name': 'lint', 'bucket': 'pass' } ] ),
      ),
   )

   assert RequiredCheckWaiter.read_checks( 'branch' ) == [
      RequiredCheck( 'lint', 'pass' ),
   ]


def Test_Wait_TestChecksPass_ExpectTrue(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      RequiredCheckWaiter,
      'read_checks',
      lambda branch: passing_checks(),
   )

   assert RequiredCheckWaiter.wait( 'branch' ) is True


def Test_Wait_TestChecksFail_ExpectFalse(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   checks = passing_checks()
   checks[ 1 ] = RequiredCheck( checks[ 1 ].name, 'fail' )
   monkeypatch.setattr(
      RequiredCheckWaiter,
      'read_checks',
      lambda branch: checks,
   )

   assert RequiredCheckWaiter.wait( 'branch' ) is False


def Test_Wait_TestDeadlineReached_ExpectFalse(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   times = iter( [ 0, RequiredCheckWaiter.WAIT_LIMIT_SECONDS ] )
   monkeypatch.setattr(
      RequiredCheckWaiter,
      'read_checks',
      lambda branch: [],
   )
   monkeypatch.setattr(
      'tools.fix.required_check_waiter.time.monotonic',
      lambda: next( times ),
   )

   assert RequiredCheckWaiter.wait( 'branch' ) is False


def Test_Wait_TestPendingThenPassed_ExpectTrue(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   reads = iter( [ [], passing_checks() ] )
   monkeypatch.setattr(
      RequiredCheckWaiter,
      'read_checks',
      lambda branch: next( reads ),
   )
   monkeypatch.setattr(
      'tools.fix.required_check_waiter.time.monotonic',
      lambda: 0,
   )
   monkeypatch.setattr(
      'tools.fix.required_check_waiter.time.sleep',
      lambda seconds: None,
   )

   assert RequiredCheckWaiter.wait( 'branch' ) is True


def Test_Main_TestPassed_ExpectExitCode0(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( RequiredCheckWaiter, 'wait', lambda branch: True )
   monkeypatch.setattr( 'sys.argv', [ 'required_check_waiter', 'branch' ] )

   assert RequiredCheckWaiter.main() == 0


def Test_Main_TestFailed_ExpectExitCode1(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( RequiredCheckWaiter, 'wait', lambda branch: False )
   monkeypatch.setattr( 'sys.argv', [ 'required_check_waiter', 'branch' ] )

   assert RequiredCheckWaiter.main() == 1
