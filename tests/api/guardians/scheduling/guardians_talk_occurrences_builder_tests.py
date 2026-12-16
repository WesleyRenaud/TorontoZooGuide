from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from datetime import date
from datetime import time

from api_test_support.frozen_datetime import patch_database_today
from api_test_support.test_places import TestPlaces
import pytest

from api.guardians.data_access.guardians_talk_cancellation_record import GuardiansTalkCancellationRecord
from api.guardians.data_access.guardians_talk_occurrence_record import GuardiansTalkOccurrenceRecord
from api.guardians.data_access.guardians_talk_schedule_record import GuardiansTalkScheduleRecord
from api.guardians.scheduling.guardians_talk_occurrences_builder import GuardiansTalkOccurrencesBuilder
from api.shared.date_values import DateValues

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
DATE_2026_06_15 = DateValues.date_key_string( date( 2026, 6, 15 ) )
DATE_2026_06_16 = DateValues.date_key_string( date( 2026, 6, 16 ) )
DATE_2026_06_21 = DateValues.date_key_string( date( 2026, 6, 21 ) )
DATE_2026_06_22 = DateValues.date_key_string( date( 2026, 6, 22 ) )
TIME_11_00_AM = DateValues.display_time_string( time( 11, 0 ) )

FROZEN_TODAY = date( 2026, 6, 15 )
TALK_TIME = DateValues.display_time_string( time( 10, 0 ) )
STATION_COORD = 0.0


@pytest.fixture
def freeze_database_today( monkeypatch: pytest.MonkeyPatch ) -> Callable[ [ date ], None ]:
   def freeze( value: date ) -> None:
      patch_database_today( monkeypatch, value )

   return freeze


def _schedule_record() -> GuardiansTalkScheduleRecord:
   return GuardiansTalkScheduleRecord(
      name=AFRICAN_LION,
      location=AFRICA_SAVANNA,
      x_coord=STATION_COORD,
      y_coord=STATION_COORD,
      maximum_duration=30,
      schedule_start_date=DateValues.date_key_string( date( 2026, 6, 1 ) ),
      schedule_end_date=DATE_2026_06_22,
      monday=True,
      tuesday=False,
      wednesday=False,
      thursday=False,
      friday=False,
      saturday=False,
      sunday=False,
      talk_time=TALK_TIME )


def _all_weekdays_schedule_record() -> GuardiansTalkScheduleRecord:
   return GuardiansTalkScheduleRecord(
      name=AFRICAN_LION,
      location=AFRICA_SAVANNA,
      x_coord=STATION_COORD,
      y_coord=STATION_COORD,
      maximum_duration=30,
      schedule_start_date=DATE_2026_06_15,
      schedule_end_date=DATE_2026_06_21,
      monday=True,
      tuesday=True,
      wednesday=True,
      thursday=True,
      friday=True,
      saturday=True,
      sunday=True,
      talk_time=TALK_TIME )


def Test_Build_TestNoScheduleRecords_ExpectEmpty(
      freeze_database_today: Callable[ [ date ], None ],
) -> None:
   freeze_database_today( FROZEN_TODAY )

   occurrences = GuardiansTalkOccurrencesBuilder.build(
      schedule_records=[],
      cancellation_records=[],
      days_ahead=7,
      start_date=FROZEN_TODAY )

   assert occurrences == []


def Test_Build_TestEndBeforeStart_ExpectEmpty(
      freeze_database_today: Callable[ [ date ], None ],
) -> None:
   freeze_database_today( FROZEN_TODAY )
   start_date = date( 2026, 11, 2 )
   schedule_record = replace(
      _all_weekdays_schedule_record(),
      schedule_start_date=start_date.isoformat(),
      schedule_end_date=FROZEN_TODAY.isoformat() )

   occurrences = GuardiansTalkOccurrencesBuilder.build(
      schedule_records=[ schedule_record ],
      cancellation_records=[],
      days_ahead=( start_date - FROZEN_TODAY ).days,
      start_date=FROZEN_TODAY )

   assert occurrences == []


def Test_Build_TestMondaySchedule_ExpectUpcomingOccurrences(
      freeze_database_today: Callable[ [ date ], None ],
) -> None:
   freeze_database_today( FROZEN_TODAY )

   occurrences = GuardiansTalkOccurrencesBuilder.build(
      schedule_records=[ _schedule_record() ],
      cancellation_records=[],
      days_ahead=7,
      start_date=FROZEN_TODAY )

   assert [ ( occurrence.date, occurrence.time ) for occurrence in occurrences ] == [
      ( DATE_2026_06_15, TALK_TIME ),
      ( DATE_2026_06_22, TALK_TIME ),
   ]


def Test_IsCancelled_TestMatchingCancellation_ExpectTrue() -> None:
   cancellations = [
      GuardiansTalkCancellationRecord(
         cancellation_date=DATE_2026_06_15,
         talk_time=TALK_TIME ),
   ]

   flag = GuardiansTalkOccurrencesBuilder.is_cancelled(
      cancellations,
      DATE_2026_06_15,
      TALK_TIME )

   assert flag


def Test_Build_TestAllWeekdaysWithCancellation_ExpectCancelledDateExcluded(
      freeze_database_today: Callable[ [ date ], None ],
) -> None:
   freeze_database_today( FROZEN_TODAY )
   cancellations = [
      GuardiansTalkCancellationRecord(
         cancellation_date=DateValues.date_key_string( date( 2026, 6, 18 ) ),
         talk_time=TALK_TIME ),
   ]

   occurrences = GuardiansTalkOccurrencesBuilder.build(
      schedule_records=[ _all_weekdays_schedule_record() ],
      cancellation_records=cancellations,
      days_ahead=6,
      start_date=FROZEN_TODAY )

   assert { occurrence.date for occurrence in occurrences } == {
      DATE_2026_06_15,
      DATE_2026_06_16,
      DateValues.date_key_string( date( 2026, 6, 17 ) ),
      DateValues.date_key_string( date( 2026, 6, 19 ) ),
      DateValues.date_key_string( date( 2026, 6, 20 ) ),
      DATE_2026_06_21,
   }


def Test_Build_TestCancelledOccurrenceAndExtraOccurrence_ExpectFilteredMerged(
      freeze_database_today: Callable[ [ date ], None ],
) -> None:
   freeze_database_today( FROZEN_TODAY )
   cancellations = [
      GuardiansTalkCancellationRecord(
         cancellation_date=DATE_2026_06_15,
         talk_time=TALK_TIME ),
   ]
   extra_occurrences = [
      GuardiansTalkOccurrenceRecord(
         occurrence_date=DATE_2026_06_16,
         talk_time=TIME_11_00_AM ),
   ]

   occurrences = GuardiansTalkOccurrencesBuilder.build(
      schedule_records=[ _schedule_record() ],
      cancellation_records=cancellations,
      days_ahead=7,
      start_date=FROZEN_TODAY,
      occurrence_records=extra_occurrences )

   assert [ ( occurrence.date, occurrence.time ) for occurrence in occurrences ] == [
      ( DATE_2026_06_16, TIME_11_00_AM ),
      ( DATE_2026_06_22, TALK_TIME ),
   ]
