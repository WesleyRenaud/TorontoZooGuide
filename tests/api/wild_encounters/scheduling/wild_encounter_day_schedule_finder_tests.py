from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.models.wild_encounter import WildEncounter
from api.shared.date_values import DateValues
from api.wild_encounters.scheduling.wild_encounter_day_schedule_finder import WildEncounterDayScheduleFinder

KANGAROO_IS_NOT_SCHEDULED_ON_JULY_9 = 'Kangaroo is not scheduled on July 9.'

ENCOUNTER_TIME = DateValues.display_time_string( time( 15, 30 ) )


def _encounter(
      *,
      name: str = 'Kangaroo',
      start_time: str = ENCOUNTER_TIME,
      is_available: bool = True,
      unavailable_message: str | None = None ) -> WildEncounter:
   return WildEncounter(
      name=name,
      meeting_spot=TestPlaces.encounters.WILD_ENCOUNTER_EURASIA_MEETING_SPOT,
      link='https://example.test',
      start_time=start_time,
      end_time=DateValues.display_time_string( time( 16, 15 ) ),
      is_available=is_available,
      unavailable_message=unavailable_message )


def Test_FindOnDaySchedule_TestMatchingEncounter_ExpectEncounter() -> None:
   day_schedule = [ _encounter() ]

   match = WildEncounterDayScheduleFinder.find_on_day_schedule(
      day_schedule,
      'kangaroo',
      start_time=ENCOUNTER_TIME )

   assert match is not None
   assert match.name == 'Kangaroo'
   assert match.start_time == ENCOUNTER_TIME


def Test_FindOnDaySchedule_TestBlankEncounterName_ExpectNone() -> None:
   day_schedule = [ _encounter() ]

   match = WildEncounterDayScheduleFinder.find_on_day_schedule(
      day_schedule,
      '',
      start_time=ENCOUNTER_TIME )

   assert match is None


def Test_FindOnDaySchedule_TestUnavailableEncounter_ExpectUnavailableMatch() -> None:
   day_schedule = [
      _encounter(
         is_available=False,
         unavailable_message=KANGAROO_IS_NOT_SCHEDULED_ON_JULY_9 ),
   ]

   match = WildEncounterDayScheduleFinder.find_on_day_schedule(
      day_schedule,
      'Kangaroo',
      start_time=ENCOUNTER_TIME )

   assert match is not None
   assert match.is_available is False
   assert match.unavailable_message == KANGAROO_IS_NOT_SCHEDULED_ON_JULY_9


def Test_FindOnDaySchedule_TestInvalidStartTime_ExpectNone() -> None:
   result = WildEncounterDayScheduleFinder.find_on_day_schedule(
      [ _encounter() ],
      'Kangaroo',
      start_time=None,
   )

   assert result is None


def Test_FindOnDaySchedule_TestNoMatchingStartTime_ExpectNone() -> None:
   result = WildEncounterDayScheduleFinder.find_on_day_schedule(
      [ _encounter( start_time=ENCOUNTER_TIME ) ],
      'Kangaroo',
      start_time=DateValues.display_time_string( time( 14, 0 ) ),
   )

   assert result is None
