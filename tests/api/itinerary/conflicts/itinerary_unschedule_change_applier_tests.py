from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.conflicts.itinerary_unschedule_change_applier import ItineraryUnscheduleChangeApplier
from api.itinerary.conflicts.itinerary_unschedule_requirements import ItineraryUnscheduleRequirements
from api.itinerary.data_access.validated_itinerary import ValidatedItinerary
from api.models.animal_diff import AnimalDiff
from api.models.attraction_diff import AttractionDiff
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.models.itinerary_event import ItineraryEvent
from api.models.wild_encounter_diff import WildEncounterDiff
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryEventType, Position

TIME_12_00_PM = DateValues.display_time_string( time( 12, 0 ) )
TIME_12_30_PM = DateValues.display_time_string( time( 12, 30 ) )
TIME_2_45_PM = DateValues.display_time_string( time( 14, 45 ) )

def _validated_with_scheduled_guest_items() -> ValidatedItinerary:
   return ValidatedItinerary(
      arrival_time=DateValues.display_time_string( time( 9, 0 ) ),
      departure_time=DateValues.display_time_string( time( 17, 0 ) ),
      animals=[
         AnimalDiff(
            species=TestPlaces.animals.AFRICAN_LION,
            exhibit=TestPlaces.exhibits.AFRICA_SAVANNA,
            old_likelihood=100,
            new_likelihood=100,
            start_time=DateValues.display_time_string( time( 14, 30 ) ),
            end_time=TIME_2_45_PM ),
      ],
      attractions=[
         AttractionDiff(
            name=TestPlaces.attractions.CONSERVATION_CAROUSEL,
            old_likelihood=100,
            new_likelihood=100,
            start_time=DateValues.display_time_string( time( 11, 0 ) ),
            end_time=DateValues.display_time_string( time( 11, 15 ) ) ),
      ],
      guardians_talks=[],
      wild_encounters=[],
      events=[
         ItineraryEvent(
            event_type=ItineraryEventType.LUNCH,
            start_time=TIME_12_00_PM,
            end_time=TIME_12_30_PM ),
      ],
   )


def Test_Apply_TestNoRequirements_ExpectUnchangedValidated() -> None:
   validated = _validated_with_scheduled_guest_items()
   lion = validated.animals[ Position.FIRST ]
   carousel = validated.attractions[ Position.FIRST ]
   events = list( validated.events )

   result = ItineraryUnscheduleChangeApplier.apply(
      validated,
      ItineraryUnscheduleRequirements( talks=[], encounters=[] ) )

   assert result is validated
   assert result.animals[ Position.FIRST ].start_time == lion.start_time
   assert result.attractions[ Position.FIRST ].start_time == carousel.start_time
   assert result.events == events


def Test_Apply_TestEncounterOverlap_ExpectGuestSchedulesCleared() -> None:
   validated = _validated_with_scheduled_guest_items()
   requirements = ItineraryUnscheduleRequirements(
      talks=[],
      encounters=[
         WildEncounterDiff(
            name='Guardians of White Rhinos',
            is_deleted=False,
            start_time=DateValues.display_time_string( time( 14, 0 ) ),
            end_time=TIME_2_45_PM,
            meeting_spot=TestPlaces.encounters.WILD_ENCOUNTER_AFRICA_MEETING_SPOT,
            link='https://example.com/rhino' ),
      ],
   )

   result = ItineraryUnscheduleChangeApplier.apply( validated, requirements )

   assert result.animals[ Position.FIRST ].start_time is None
   assert result.animals[ Position.FIRST ].end_time is None
   assert result.attractions[ Position.FIRST ].start_time is None
   assert result.attractions[ Position.FIRST ].end_time is None
   assert result.events == validated.events


def Test_Apply_TestTalkOverlap_ExpectGuestSchedulesCleared() -> None:
   validated = _validated_with_scheduled_guest_items()
   requirements = ItineraryUnscheduleRequirements(
      talks=[
         GuardiansTalkDiff(
            name='Nile Soft-Shelled Turtle',
            is_deleted=False,
            start_time=TIME_12_00_PM,
            end_time=TIME_12_30_PM,
            location=TestPlaces.exhibits.AFRICAN_RAINFOREST_PAVILION ),
      ],
      encounters=[],
   )

   result = ItineraryUnscheduleChangeApplier.apply( validated, requirements )

   assert result.animals[ Position.FIRST ].start_time is None
   assert result.attractions[ Position.FIRST ].start_time is None
   assert result.events == []
