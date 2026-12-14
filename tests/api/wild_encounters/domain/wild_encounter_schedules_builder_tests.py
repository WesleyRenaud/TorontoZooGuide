from __future__ import annotations

from datetime import date
from datetime import time

from api.shared.date_values import DateValues
from api.wild_encounters.data_access.wild_encounter_schedule_listing_record import WildEncounterScheduleListingRecord
from api.wild_encounters.domain.wild_encounter_schedule import WildEncounterSchedule
from api.wild_encounters.domain.wild_encounter_schedules_builder import WildEncounterSchedulesBuilder

DATE_2026_11_01 = DateValues.date_key_string( date( 2026, 11, 1 ) )
DATE_2026_11_05 = DateValues.date_key_string( date( 2026, 11, 5 ) )
TIME_11_00_AM = DateValues.display_time_string( time( 11, 0 ) )

GIRAFFE = 'Giraffe'


def _record(
      name: str,
      start: str,
      end: str | None,
      *,
      monday: bool = False,
      sunday: bool = False ) -> WildEncounterScheduleListingRecord:
   return WildEncounterScheduleListingRecord(
      wild_encounter=name,
      schedule_start_date=start,
      schedule_end_date=end,
      encounter_time=TIME_11_00_AM,
      monday=monday,
      tuesday=False,
      wednesday=False,
      thursday=False,
      friday=False,
      saturday=False,
      sunday=sunday,
   )


def _monday_schedule() -> WildEncounterSchedule:
   return WildEncounterSchedulesBuilder.build( [
      _record( GIRAFFE, DATE_2026_11_01, DATE_2026_11_05, monday=True ),
   ] )[ 0 ]


def Test_Build_TestListings_ExpectNameDatesAndWeekdays() -> None:
   schedules = WildEncounterSchedulesBuilder.build( [
      _record( GIRAFFE, DATE_2026_11_01, DATE_2026_11_05, monday=True ),
      _record( 'Kangaroo', DateValues.date_key_string( date( 2026, 11, 2 ) ), None, sunday=True ),
   ] )

   assert schedules == [
      WildEncounterSchedule(
         name=GIRAFFE,
         start=date( 2026, 11, 1 ),
         end=date( 2026, 11, 5 ),
         encounter_time=TIME_11_00_AM,
         monday=True,
         tuesday=False,
         wednesday=False,
         thursday=False,
         friday=False,
         saturday=False,
         sunday=False,
      ),
      WildEncounterSchedule(
         name='Kangaroo',
         start=date( 2026, 11, 2 ),
         end=None,
         encounter_time=TIME_11_00_AM,
         monday=False,
         tuesday=False,
         wednesday=False,
         thursday=False,
         friday=False,
         saturday=False,
         sunday=True,
      ),
   ]


def Test_Covers_TestOpenEndedRange_ExpectStartThroughLaterDates() -> None:
   schedule = _monday_schedule()

   assert not schedule.covers( date( 2026, 10, 31 ) )
   assert schedule.covers( date( 2026, 11, 1 ) )
   assert schedule.covers( date( 2026, 11, 4 ) )
   assert schedule.covers( date( 2026, 11, 5 ) )
   assert not schedule.covers( date( 2026, 11, 6 ) )


def Test_Covers_TestMissingStart_ExpectNotCovered() -> None:
   schedule = WildEncounterSchedule(
      name=GIRAFFE,
      start=None,
      end=date( 2026, 11, 5 ),
      encounter_time=TIME_11_00_AM,
      monday=True,
      tuesday=False,
      wednesday=False,
      thursday=False,
      friday=False,
      saturday=False,
      sunday=False,
   )

   assert not schedule.covers( date( 2026, 11, 1 ) )


def Test_LastDay_TestEndDate_ExpectThatDay() -> None:
   assert _monday_schedule().last_day() == date( 2026, 11, 5 )


def Test_LastDay_TestOpenEnded_ExpectNone() -> None:
   schedule = WildEncounterSchedulesBuilder.build( [
      _record( GIRAFFE, DATE_2026_11_01, None, monday=True ),
   ] )[ 0 ]

   assert schedule.last_day() == None


def Test_WeekdayIndexes_TestMondayAndSunday_ExpectPythonWeekdays() -> None:
   schedule = WildEncounterSchedulesBuilder.build( [
      _record( GIRAFFE, DATE_2026_11_01, None, monday=True, sunday=True ),
   ] )[ 0 ]

   assert schedule.weekday_indexes() == { 0, 6 }


def Test_Dates_TestMondayInsideRange_ExpectThatMonday() -> None:
   schedule = _monday_schedule()

   assert WildEncounterSchedule.dates(
      [ schedule ],
      GIRAFFE,
      date( 2026, 11, 1 ),
      date( 2026, 11, 5 ),
   ) == [ date( 2026, 11, 2 ) ]
