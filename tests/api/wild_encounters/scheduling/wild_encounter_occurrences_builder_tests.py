from __future__ import annotations

from collections.abc import Callable
from datetime import date
from datetime import time

from api_test_support.frozen_datetime import patch_database_today
from api_test_support.test_places import TestPlaces
import pytest

from api.shared.date_values import DateValues
from api.wild_encounters.data_access.wild_encounter_cancellation_record import WildEncounterCancellationRecord
from api.wild_encounters.data_access.wild_encounter_schedule_record import WildEncounterScheduleRecord
from api.wild_encounters.scheduling.wild_encounter_occurrences_builder import WildEncounterOccurrencesBuilder

AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
DATE_2026_06_15 = DateValues.date_key_string( date( 2026, 6, 15 ) )
DATE_2026_06_21 = DateValues.date_key_string( date( 2026, 6, 21 ) )
DATE_2026_06_22 = DateValues.date_key_string( date( 2026, 6, 22 ) )
GIRAFFE_FEEDING = TestPlaces.encounters.GIRAFFE_FEEDING

FROZEN_TODAY = date( 2026, 6, 15 )
ENCOUNTER_TIME = DateValues.display_time_string( time( 14, 0 ) )
STATION_COORD = 0.0


@pytest.fixture
def freeze_database_today( monkeypatch: pytest.MonkeyPatch ) -> Callable[ [ date ], None ]:
   def freeze( value: date ) -> None:
      patch_database_today( monkeypatch, value )

   return freeze


def _schedule_record() -> WildEncounterScheduleRecord:
   return WildEncounterScheduleRecord(
      name=GIRAFFE_FEEDING,
      meeting_spot=AFRICA_SAVANNA,
      link=None,
      maximum_duration=45,
      x_coord=STATION_COORD,
      y_coord=STATION_COORD,
      region='Africa',
      schedule_start_date=DateValues.date_key_string( date( 2026, 6, 1 ) ),
      schedule_end_date=DATE_2026_06_22,
      monday=True,
      tuesday=False,
      wednesday=False,
      thursday=False,
      friday=False,
      saturday=False,
      sunday=False,
      encounter_time=ENCOUNTER_TIME,
      is_cancelled=False )


def _all_weekdays_schedule_record() -> WildEncounterScheduleRecord:
   return WildEncounterScheduleRecord(
      name=GIRAFFE_FEEDING,
      meeting_spot=AFRICA_SAVANNA,
      link=None,
      maximum_duration=45,
      x_coord=STATION_COORD,
      y_coord=STATION_COORD,
      region='Africa',
      schedule_start_date=DATE_2026_06_15,
      schedule_end_date=DATE_2026_06_21,
      monday=True,
      tuesday=True,
      wednesday=True,
      thursday=True,
      friday=True,
      saturday=True,
      sunday=True,
      encounter_time=ENCOUNTER_TIME,
      is_cancelled=False )


def Test_Build_TestNoScheduleRecords_ExpectEmpty(
      freeze_database_today: Callable[ [ date ], None ],
) -> None:
   freeze_database_today( FROZEN_TODAY )

   occurrences = WildEncounterOccurrencesBuilder.build(
      schedule_records=[],
      cancellation_records=[],
      days_ahead=7 )

   assert occurrences == []


def Test_Build_TestMondaySchedule_ExpectUpcomingOccurrences(
      freeze_database_today: Callable[ [ date ], None ],
) -> None:
   freeze_database_today( FROZEN_TODAY )

   occurrences = WildEncounterOccurrencesBuilder.build(
      schedule_records=[ _schedule_record() ],
      cancellation_records=[],
      days_ahead=7 )

   assert [ ( occurrence.date, occurrence.time ) for occurrence in occurrences ] == [
      ( DATE_2026_06_15, ENCOUNTER_TIME ),
      ( DATE_2026_06_22, ENCOUNTER_TIME ),
   ]


def Test_IsCancelled_TestMatchingCancellation_ExpectTrue() -> None:
   cancellations = [
      WildEncounterCancellationRecord(
         cancellation_date=DATE_2026_06_15,
         encounter_time=ENCOUNTER_TIME ),
   ]

   flag = WildEncounterOccurrencesBuilder.is_cancelled(
      cancellations,
      DATE_2026_06_15,
      ENCOUNTER_TIME )

   assert flag


def Test_Build_TestAllWeekdaysWithCancellation_ExpectCancelledDateExcluded(
      freeze_database_today: Callable[ [ date ], None ],
) -> None:
   freeze_database_today( FROZEN_TODAY )
   cancellations = [
      WildEncounterCancellationRecord(
         cancellation_date=DateValues.date_key_string( date( 2026, 6, 18 ) ),
         encounter_time=ENCOUNTER_TIME ),
   ]

   occurrences = WildEncounterOccurrencesBuilder.build(
      schedule_records=[ _all_weekdays_schedule_record() ],
      cancellation_records=cancellations,
      days_ahead=6 )

   assert { occurrence.date for occurrence in occurrences } == {
      DATE_2026_06_15,
      DateValues.date_key_string( date( 2026, 6, 16 ) ),
      DateValues.date_key_string( date( 2026, 6, 17 ) ),
      DateValues.date_key_string( date( 2026, 6, 19 ) ),
      DateValues.date_key_string( date( 2026, 6, 20 ) ),
      DATE_2026_06_21,
   }


def Test_Build_TestCancelledOccurrence_ExpectExcluded(
      freeze_database_today: Callable[ [ date ], None ],
) -> None:
   freeze_database_today( FROZEN_TODAY )
   cancellations = [
      WildEncounterCancellationRecord(
         cancellation_date=DATE_2026_06_15,
         encounter_time=ENCOUNTER_TIME ),
   ]

   occurrences = WildEncounterOccurrencesBuilder.build(
      schedule_records=[ _schedule_record() ],
      cancellation_records=cancellations,
      days_ahead=7 )

   assert [ ( occurrence.date, occurrence.time ) for occurrence in occurrences ] == [
      ( DATE_2026_06_22, ENCOUNTER_TIME ),
   ]
