from __future__ import annotations

from datetime import date
from datetime import time
from typing import Any
from typing import NamedTuple

from api_test_support.request_connection_test_support import STUB_REQUEST_CONNECTION
from api_test_support.test_places import TestPlaces
import pytest

from api.attractions.data_access.attraction_hours_schedule_provider import AttractionHoursScheduleProvider
from api.attractions.data_access.attraction_hours_schedule_record import AttractionHoursScheduleRecord
from api.attractions.scheduling.attraction_hours_schedule import AttractionHoursSchedule
from api.attractions.scheduling.attraction_hours_schedule_conflict_resolver import AttractionHoursScheduleConflictResolver
from api.shared.date_values import DateValues
from api.shared.opening_schedule_conflict_saver import OpeningScheduleConflictSaver
from api.shared.opening_schedule_conflict_trimmer import OpeningScheduleConflictTrimmer
from api.types import Types

class SaverCall( NamedTuple ):
   item: AttractionHoursSchedule
   fetch_conflicts: Any


class TrimCall( NamedTuple ):
   conflict: AttractionHoursScheduleRecord
   schedule: AttractionHoursSchedule


CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
WEEKDAY_START = DateValues.display_time_string( time( 10, 0 ) )
WEEKDAY_END = DateValues.display_time_string( time( 16, 0 ) )
WEEKEND_START = DateValues.display_time_string( time( 9, 0 ) )
WEEKEND_END = DateValues.display_time_string( time( 17, 0 ) )


def _schedule() -> AttractionHoursSchedule:
   return AttractionHoursSchedule(
      attraction=CAROUSEL,
      start_date=START_DATE,
      end_date=END_DATE,
      weekday_start_time=WEEKDAY_START,
      weekday_end_time=WEEKDAY_END,
      weekend_holiday_start_time=WEEKEND_START,
      weekend_holiday_end_time=WEEKEND_END )


def _conflict_record() -> AttractionHoursScheduleRecord:
   return AttractionHoursScheduleRecord(
      attraction=CAROUSEL,
      schedule_start_date=START_DATE,
      schedule_end_date=END_DATE,
      weekday_start_time=WEEKDAY_START,
      weekday_end_time=WEEKDAY_END,
      weekend_holiday_start_time=WEEKEND_START,
      weekend_holiday_end_time=WEEKEND_END )


def Test_SaveReplacingOverlaps_TestSchedule_ExpectProviderBackedSaver(
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   schedule = _schedule()
   saver_calls: list[ SaverCall ] = []

   def save_replacing_overlaps(
         _conn: Types.Connection,
         item: AttractionHoursSchedule,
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

   result = AttractionHoursScheduleConflictResolver.save_replacing_overlaps(
      STUB_REQUEST_CONNECTION,
      schedule )

   assert result is True
   assert saver_calls == [
      SaverCall( schedule, AttractionHoursScheduleProvider.fetch_hours_schedule_conflicts ),
   ]


def Test_SaveTrimmingOverlaps_TestSchedule_ExpectProviderBackedSaver(
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   schedule = _schedule()
   saver_calls: list[ AttractionHoursSchedule ] = []

   def save_trimming_overlaps(
         _conn: Types.Connection,
         item: AttractionHoursSchedule,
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

   result = AttractionHoursScheduleConflictResolver.save_trimming_overlaps(
      STUB_REQUEST_CONNECTION,
      schedule )

   assert result is True
   assert saver_calls == [ schedule ]


def Test_TrimConflict_TestConflictAndSchedule_ExpectTrimmerDelegation(
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   conflict = _conflict_record()
   schedule = _schedule()
   trim_calls: list[ TrimCall ] = []

   def trim(
         _conn: Types.Connection,
         item: AttractionHoursScheduleRecord,
         schedule_item: AttractionHoursSchedule,
         *,
         delete_conflict: Any,
         update_dates: Any,
         insert_copy: Any,
   ) -> None:
      trim_calls.append( TrimCall( item, schedule_item ) )

   monkeypatch.setattr( OpeningScheduleConflictTrimmer, 'trim', trim )

   AttractionHoursScheduleConflictResolver.trim_conflict(
      STUB_REQUEST_CONNECTION,
      conflict,
      schedule )

   assert trim_calls == [ TrimCall( conflict, schedule ) ]
