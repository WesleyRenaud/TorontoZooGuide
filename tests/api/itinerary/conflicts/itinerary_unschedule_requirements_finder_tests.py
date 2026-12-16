from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.conflicts.itinerary_unschedule_requirements_finder import ItineraryUnscheduleRequirementsFinder
from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.data_access.validated_itinerary import ValidatedItinerary
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.models.wild_encounter_diff import WildEncounterDiff
from api.shared.date_values import DateValues

GREVY_S_ZEBRA = TestPlaces.animals.GREVYS_ZEBRA
TIME_12_00_PM = DateValues.display_time_string( time( 12, 0 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )

def _saved() -> SavedItinerary:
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
            start_time=TIME_12_00_PM,
            end_time=DateValues.display_time_string( time( 12, 8 ) ) ),
      ],
   )


def Test_Find_TestOverlappingTalkAndEncounter_ExpectRequirements() -> None:
   talk = GuardiansTalkDiff(
      name=GREVY_S_ZEBRA,
      is_deleted=False,
      start_time=TIME_12_00_PM,
      end_time=DateValues.display_time_string( time( 12, 30 ) ) )
   encounter = WildEncounterDiff(
      name=TestPlaces.exhibits.AFRICAN_RAINFOREST,
      is_deleted=False,
      start_time=TIME_12_00_PM,
      end_time=DateValues.display_time_string( time( 12, 45 ) ) )
   validated = ValidatedItinerary(
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animals=[],
      attractions=[],
      guardians_talks=[ talk ],
      wild_encounters=[ encounter ],
      events=[],
   )

   requirements = ItineraryUnscheduleRequirementsFinder.find( _saved(), validated )

   assert [ item.name for item in requirements.talks ] == [ talk.name ]
   assert [ item.name for item in requirements.encounters ] == [ encounter.name ]


def Test_Find_TestNoOverlaps_ExpectEmptyRequirements() -> None:
   talk = GuardiansTalkDiff(
      name=GREVY_S_ZEBRA,
      is_deleted=False,
      start_time=DateValues.display_time_string( time( 14, 0 ) ),
      end_time=DateValues.display_time_string( time( 14, 30 ) ) )
   validated = ValidatedItinerary(
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animals=[],
      attractions=[],
      guardians_talks=[ talk ],
      wild_encounters=[],
      events=[],
   )

   requirements = ItineraryUnscheduleRequirementsFinder.find( _saved(), validated )

   assert requirements.talks == []
   assert requirements.encounters == []
