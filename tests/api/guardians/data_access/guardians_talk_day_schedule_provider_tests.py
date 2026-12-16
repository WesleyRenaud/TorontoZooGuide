from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.request_connection_test_support import STUB_REQUEST_CONNECTION
from api_test_support.test_places import TestPlaces
import pytest

from api.guardians.data_access.guardians_talk_day_schedule_provider import GuardiansTalkDayScheduleProvider
from api.guardians.data_access.guardians_talk_day_schedule_record import GuardiansTalkDayScheduleRecord
from api.guardians.data_access.guardians_talk_occurrence_provider import GuardiansTalkOccurrenceProvider
from api.guardians.data_access.guardians_talk_schedule_provider import GuardiansTalkScheduleProvider
from api.guardians.data_access.guardians_talk_schedule_record import GuardiansTalkScheduleRecord
from api.shared.date_values import DateValues
from api.shared.enums.position import Position
from api.types import Types

TIME_1_00_PM = DateValues.display_time_string( time( 13, 0 ) )
TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )

TALK_NAME = TestPlaces.animals.AFRICAN_LION
TALK_LOCATION = TestPlaces.exhibits.AFRICA_SAVANNA
STATION_COORD = 0.0
WEDNESDAY_VISIT_DATE = DateValues.date_key_string( date( 2026, 6, 17 ) )
THURSDAY_VISIT_DATE = DateValues.date_key_string( date( 2026, 6, 18 ) )
ADDED_OCCURRENCE_DATE = DateValues.date_key_string( date( 2026, 6, 15 ) )
ADDED_TALK_TIME = DateValues.display_time_string( time( 11, 0 ) )


def _schedule_record(
      *,
      talk_time: str,
      wednesday: bool = False,
      thursday: bool = False ) -> GuardiansTalkScheduleRecord:
   return GuardiansTalkScheduleRecord(
      name=TALK_NAME,
      location=TALK_LOCATION,
      x_coord=STATION_COORD,
      y_coord=STATION_COORD,
      maximum_duration=30,
      schedule_start_date=DateValues.date_key_string( date( 2026, 6, 1 ) ),
      schedule_end_date=DateValues.date_key_string( date( 2026, 6, 30 ) ),
      monday=False,
      tuesday=False,
      wednesday=wednesday,
      thursday=thursday,
      friday=False,
      saturday=False,
      sunday=False,
      talk_time=talk_time )


def _added_occurrence_day_record() -> GuardiansTalkDayScheduleRecord:
   return GuardiansTalkDayScheduleRecord(
      name=TALK_NAME,
      location=TALK_LOCATION,
      x_coord=STATION_COORD,
      y_coord=STATION_COORD,
      maximum_duration=30,
      talk_time=ADDED_TALK_TIME )


def Test_FetchDayScheduleRecords_TestInvalidTargetDate_ExpectEmpty(
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   def fetch_day_schedule_records_from_schedule(
         _conn: Types.Connection,
         _target_date: Types.DateKey,
   ) -> list[ GuardiansTalkScheduleRecord ]:
      raise AssertionError( 'schedule provider should not be called for invalid dates' )

   monkeypatch.setattr(
      GuardiansTalkScheduleProvider,
      'fetch_day_schedule_records_from_schedule',
      fetch_day_schedule_records_from_schedule )

   day_schedule_records = GuardiansTalkDayScheduleProvider.fetch_day_schedule_records(
      STUB_REQUEST_CONNECTION,
      None )

   assert day_schedule_records == []


def Test_FetchDayScheduleRecords_TestDifferentWeekdayTimes_ExpectMatchingTalkTimeOnly(
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   def fetch_day_schedule_records_from_schedule(
         _conn: Types.Connection,
         _target_date: Types.DateKey,
   ) -> list[ GuardiansTalkScheduleRecord ]:
      return [
         _schedule_record( talk_time=TIME_1_00_PM, wednesday=True ),
         _schedule_record( talk_time=TIME_2_00_PM, thursday=True ),
      ]

   def fetch_day_schedule_records_from_occurrences(
         _conn: Types.Connection,
         _target_date: Types.DateKey,
   ) -> list[ GuardiansTalkDayScheduleRecord ]:
      return []

   monkeypatch.setattr(
      GuardiansTalkScheduleProvider,
      'fetch_day_schedule_records_from_schedule',
      fetch_day_schedule_records_from_schedule )
   monkeypatch.setattr(
      GuardiansTalkOccurrenceProvider,
      'fetch_day_schedule_records_from_occurrences',
      fetch_day_schedule_records_from_occurrences )

   wednesday_records = GuardiansTalkDayScheduleProvider.fetch_day_schedule_records(
      STUB_REQUEST_CONNECTION,
      WEDNESDAY_VISIT_DATE )
   thursday_records = GuardiansTalkDayScheduleProvider.fetch_day_schedule_records(
      STUB_REQUEST_CONNECTION,
      THURSDAY_VISIT_DATE )

   assert [ record.talk_time for record in wednesday_records ] == [ TIME_1_00_PM ]
   assert [ record.talk_time for record in thursday_records ] == [ TIME_2_00_PM ]


def Test_FetchDayScheduleRecords_TestAddedOccurrenceWithoutSchedule_ExpectAddedTalkIncluded(
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   def fetch_day_schedule_records_from_schedule(
         _conn: Types.Connection,
         _target_date: Types.DateKey,
   ) -> list[ GuardiansTalkScheduleRecord ]:
      return []

   def fetch_day_schedule_records_from_occurrences(
         _conn: Types.Connection,
         target_date: Types.DateKey,
   ) -> list[ GuardiansTalkDayScheduleRecord ]:
      if target_date == ADDED_OCCURRENCE_DATE:
         return [ _added_occurrence_day_record() ]

      return []

   monkeypatch.setattr(
      GuardiansTalkScheduleProvider,
      'fetch_day_schedule_records_from_schedule',
      fetch_day_schedule_records_from_schedule )
   monkeypatch.setattr(
      GuardiansTalkOccurrenceProvider,
      'fetch_day_schedule_records_from_occurrences',
      fetch_day_schedule_records_from_occurrences )

   records = GuardiansTalkDayScheduleProvider.fetch_day_schedule_records(
      STUB_REQUEST_CONNECTION,
      ADDED_OCCURRENCE_DATE )

   assert len( records ) == 1
   assert records[ Position.FIRST ].talk_time == ADDED_TALK_TIME
