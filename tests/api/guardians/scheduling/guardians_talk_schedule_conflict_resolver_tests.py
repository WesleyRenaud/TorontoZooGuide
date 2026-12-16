from __future__ import annotations

from datetime import date
from datetime import time
from typing import Any
from typing import NamedTuple

from api_test_support.request_connection_test_support import STUB_REQUEST_CONNECTION
from api_test_support.test_places import TestPlaces
import pytest

from api.guardians.data_access.guardians_talk_schedule_provider import GuardiansTalkScheduleProvider
from api.guardians.data_access.guardians_talk_schedule_record import GuardiansTalkScheduleRecord
from api.guardians.scheduling.guardians_talk_schedule_conflict_resolver import GuardiansTalkScheduleConflictResolver
from api.guardians.scheduling.guardians_talk_schedule_input import GuardiansTalkScheduleInput
from api.shared.date_values import DateValues
from api.shared.opening_schedule_conflict_saver import OpeningScheduleConflictSaver
from api.shared.opening_schedule_conflict_trimmer import OpeningScheduleConflictTrimmer
from api.types import Types


class SaverCall( NamedTuple ):
   item: GuardiansTalkScheduleInput
   fetch_conflicts: Any


class TrimCall( NamedTuple ):
   conflict: GuardiansTalkScheduleRecord
   schedule: GuardiansTalkScheduleInput


TALK_NAME = TestPlaces.animals.AFRICAN_LION
TALK_LOCATION = TestPlaces.exhibits.AFRICA_SAVANNA
TALK_TIME = DateValues.display_time_string( time( 10, 0 ) )
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
MESSAGE = 'June schedule.'


def _schedule_input( *, talk_time: str = TALK_TIME ) -> GuardiansTalkScheduleInput:
   return GuardiansTalkScheduleInput(
      talk_name=TALK_NAME,
      location=TALK_LOCATION,
      start_date=START_DATE,
      end_date=END_DATE,
      talk_time=talk_time,
      monday=True,
      tuesday=False,
      wednesday=False,
      thursday=False,
      friday=False,
      saturday=False,
      sunday=False,
      message=MESSAGE )


def _schedule_record() -> GuardiansTalkScheduleRecord:
   return GuardiansTalkScheduleRecord(
      name=TALK_NAME,
      location=TALK_LOCATION,
      x_coord=0.0,
      y_coord=0.0,
      maximum_duration=30,
      schedule_start_date=START_DATE,
      schedule_end_date=END_DATE,
      monday=True,
      tuesday=False,
      wednesday=False,
      thursday=False,
      friday=False,
      saturday=False,
      sunday=False,
      talk_time=TALK_TIME )


def Test_SaveReplacingOverlaps_TestSchedule_ExpectProviderBackedSaver(
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   schedule = _schedule_input()
   saver_calls: list[ SaverCall ] = []

   def save_replacing_overlaps(
         _conn: Types.Connection,
         item: GuardiansTalkScheduleInput,
         *,
         fetch_conflicts: Any,
         delete_conflict: Any,
         insert_or_update: Any,
   ) -> bool:
      saver_calls.append( SaverCall( item, fetch_conflicts ) )
      return True

   monkeypatch.setattr(
      OpeningScheduleConflictSaver,
      'save_replacing_overlaps',
      save_replacing_overlaps )

   result = GuardiansTalkScheduleConflictResolver.save_replacing_overlaps(
      STUB_REQUEST_CONNECTION,
      schedule )

   assert result is True
   assert saver_calls == [
      SaverCall( schedule, GuardiansTalkScheduleProvider.fetch_schedule_conflicts ),
   ]


def Test_SaveTrimmingOverlaps_TestSchedule_ExpectProviderBackedSaver(
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   schedule = _schedule_input()
   saver_calls: list[ GuardiansTalkScheduleInput ] = []

   def save_trimming_overlaps(
         _conn: Types.Connection,
         item: GuardiansTalkScheduleInput,
         *,
         fetch_conflicts: Any,
         trim_conflict: Any,
         insert_or_update: Any,
   ) -> bool:
      saver_calls.append( item )
      return True

   monkeypatch.setattr(
      OpeningScheduleConflictSaver,
      'save_trimming_overlaps',
      save_trimming_overlaps )

   result = GuardiansTalkScheduleConflictResolver.save_trimming_overlaps(
      STUB_REQUEST_CONNECTION,
      schedule )

   assert result is True
   assert saver_calls == [ schedule ]


def Test_TrimConflict_TestConflictAndSchedule_ExpectTrimmerDelegation(
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   conflict = _schedule_record()
   schedule = _schedule_input()
   trim_calls: list[ TrimCall ] = []

   def trim(
         _conn: Types.Connection,
         item: GuardiansTalkScheduleRecord,
         schedule_item: GuardiansTalkScheduleInput,
         *,
         delete_conflict: Any,
         update_dates: Any,
         insert_copy: Any,
   ) -> None:
      trim_calls.append( TrimCall( item, schedule_item ) )

   monkeypatch.setattr( OpeningScheduleConflictTrimmer, 'trim', trim )

   GuardiansTalkScheduleConflictResolver.trim_conflict(
      STUB_REQUEST_CONNECTION,
      conflict,
      schedule )

   assert trim_calls == [ TrimCall( conflict, schedule ) ]
