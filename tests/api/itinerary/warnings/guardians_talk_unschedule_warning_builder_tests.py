from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.data_access.validated_itinerary import ValidatedItinerary
from api.itinerary.warnings.guardians_talk_unschedule_warning_builder import GuardiansTalkUnscheduleWarningBuilder
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.shared.calendar_dates import DateValues
from api.shared.enums import ItineraryErrorType

AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )

ZEBRA_TALK = TestPlaces.animals.GREVYS_ZEBRA


def _saved(
      *,
      animal_start: str | None = TIME_10_00_AM,
      animal_end: str | None = DateValues.display_time_string( time( 10, 8 ) ) ) -> SavedItinerary:
   return SavedItinerary(
      date_value=DateValues.date_key_string( date( 2026, 6, 15 ) ),
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=TestPlaces.animals.AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            old_likelihood=None,
            new_likelihood=100,
            start_time=animal_start,
            end_time=animal_end ),
      ],
   )


def _validated( talk: GuardiansTalkDiff ) -> ValidatedItinerary:
   return ValidatedItinerary(
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animals=[],
      attractions=[],
      guardians_talks=[ talk ],
      wild_encounters=[],
      events=[],
   )


def Test_NewTalksOverlappingSavedSchedule_TestOverlap_ExpectTalk() -> None:
   start_time = TIME_10_00_AM
   duration_minutes = 30
   talk = GuardiansTalkDiff(
      name=ZEBRA_TALK,
      is_deleted=False,
      start_time=start_time,
      end_time=DateValues.add_minutes_to_time( start_time, duration_minutes ),
      location=AFRICA_SAVANNA )
   saved = _saved()
   validated = _validated( talk )

   overlapping = GuardiansTalkUnscheduleWarningBuilder.new_talks_overlapping_saved_schedule(
      saved,
      validated )

   assert [ item.name for item in overlapping ] == [ talk.name ]


def Test_BuildIssue_TestTalks_ExpectUnscheduleIssue() -> None:
   start_time = TIME_10_00_AM
   duration_minutes = 30
   talk = GuardiansTalkDiff(
      name=ZEBRA_TALK,
      is_deleted=False,
      start_time=start_time,
      end_time=DateValues.add_minutes_to_time( start_time, duration_minutes ),
      location=AFRICA_SAVANNA )
   talks = [ talk ]

   issue = GuardiansTalkUnscheduleWarningBuilder.build_issue( talks )

   assert issue.code == ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS
   assert [ item.name for item in issue.items ] == [ talk.name ]
