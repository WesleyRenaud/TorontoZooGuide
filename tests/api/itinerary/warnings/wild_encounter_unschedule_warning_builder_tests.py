from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.data_access.validated_itinerary import ValidatedItinerary
from api.itinerary.warnings.wild_encounter_unschedule_warning_builder import WildEncounterUnscheduleWarningBuilder
from api.models.wild_encounter_diff import WildEncounterDiff
from api.shared.calendar_dates import DateValues
from api.shared.enums import ItineraryErrorType

TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )

RAINFOREST_ENCOUNTER = TestPlaces.exhibits.AFRICAN_RAINFOREST


def _saved() -> SavedItinerary:
   start_time = TIME_2_00_PM
   duration_minutes = 8
   return SavedItinerary(
      date_value=DateValues.date_key_string( date( 2026, 6, 15 ) ),
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=TestPlaces.animals.AFRICAN_LION,
            exhibit=TestPlaces.exhibits.AFRICA_SAVANNA,
            old_likelihood=None,
            new_likelihood=100,
            start_time=start_time,
            end_time=DateValues.add_minutes_to_time( start_time, duration_minutes ) ),
      ],
   )


def _validated( encounter: WildEncounterDiff ) -> ValidatedItinerary:
   return ValidatedItinerary(
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animals=[],
      attractions=[],
      guardians_talks=[],
      wild_encounters=[ encounter ],
      events=[],
   )


def Test_NewEncountersOverlappingSavedSchedule_TestOverlap_ExpectEncounter() -> None:
   start_time = TIME_2_00_PM
   duration_minutes = 45
   encounter = WildEncounterDiff(
      name=RAINFOREST_ENCOUNTER,
      is_deleted=False,
      start_time=start_time,
      end_time=DateValues.add_minutes_to_time( start_time, duration_minutes ) )
   saved = _saved()
   validated = _validated( encounter )

   overlapping = WildEncounterUnscheduleWarningBuilder.new_encounters_overlapping_saved_schedule(
      saved,
      validated )

   assert [ item.name for item in overlapping ] == [ encounter.name ]


def Test_NewEncountersOverlappingSavedSchedule_TestNoOverlap_ExpectEmpty() -> None:
   start_time = DateValues.display_time_string( time( 11, 0 ) )
   duration_minutes = 45
   encounter = WildEncounterDiff(
      name=RAINFOREST_ENCOUNTER,
      is_deleted=False,
      start_time=start_time,
      end_time=DateValues.add_minutes_to_time( start_time, duration_minutes ) )
   saved = _saved()
   validated = _validated( encounter )

   overlapping = WildEncounterUnscheduleWarningBuilder.new_encounters_overlapping_saved_schedule(
      saved,
      validated )

   assert overlapping == []


def Test_BuildIssue_TestEncounters_ExpectUnscheduleIssue() -> None:
   start_time = TIME_2_00_PM
   duration_minutes = 45
   encounter = WildEncounterDiff(
      name=RAINFOREST_ENCOUNTER,
      is_deleted=False,
      start_time=start_time,
      end_time=DateValues.add_minutes_to_time( start_time, duration_minutes ) )
   encounters = [ encounter ]

   issue = WildEncounterUnscheduleWarningBuilder.build_issue( encounters )

   assert issue.code == ItineraryErrorType.WILD_ENCOUNTER_WILL_UNSCHEDULE_ITEMS
   assert [ item.name for item in issue.items ] == [ encounter.name ]
