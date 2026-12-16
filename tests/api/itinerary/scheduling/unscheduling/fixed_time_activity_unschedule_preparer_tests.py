from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_attraction_record import ItineraryAttractionRecord
from api.itinerary.data_access.itinerary_event_record import ItineraryEventRecord
from api.itinerary.data_access.itinerary_transportation_record import ItineraryTransportationRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.data_access.validated_itinerary import ValidatedItinerary
from api.itinerary.scheduling.core.time_block import TimeBlock
from api.itinerary.scheduling.unscheduling.fixed_time_activity_unschedule_preparer import FixedTimeActivityUnschedulePreparer
from api.models.animal_diff import AnimalDiff
from api.models.attraction_diff import AttractionDiff
from api.models.itinerary_event import ItineraryEvent
from api.models.itinerary_transportation_leg import ItineraryTransportationLeg
from api.models.transportation_diff import TransportationDiff
from api.shared.calendar_dates import DateValues
from api.shared.enums import ItineraryEventType, Position

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
CONSERVATION_CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL
DATE_2026_06_15 = DateValues.date_key_string( date( 2026, 6, 15 ) )
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_10_08_AM = DateValues.display_time_string( time( 10, 8 ) )
TIME_10_15_AM = DateValues.display_time_string( time( 10, 15 ) )
TIME_10_30_AM = DateValues.display_time_string( time( 10, 30 ) )
TIME_11_00_AM = DateValues.display_time_string( time( 11, 0 ) )
TIME_12_00_PM = DateValues.display_time_string( time( 12, 0 ) )
TIME_12_30_PM = DateValues.display_time_string( time( 12, 30 ) )
TIME_1_00_PM = DateValues.display_time_string( time( 13, 0 ) )
TIME_1_30_PM = DateValues.display_time_string( time( 13, 30 ) )
TIME_2_45_PM = DateValues.display_time_string( time( 14, 45 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_9_00_AM = DateValues.display_time_string( time( 9, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )

def Test_OverlapsAnyTimeBlock_TestOverlappingTimes_ExpectTrue() -> None:
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( TIME_10_00_AM ), end_seconds=DateValues.time_value_in_seconds( TIME_10_30_AM ) ),
   ]

   result = FixedTimeActivityUnschedulePreparer.overlaps_any_time_block(
      TIME_10_15_AM,
      DateValues.display_time_string( time( 10, 45 ) ),
      blocks )

   assert result


def Test_OverlapsAnyTimeBlock_TestAdjacentTimes_ExpectFalse() -> None:
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( TIME_10_00_AM ), end_seconds=DateValues.time_value_in_seconds( TIME_10_30_AM ) ),
   ]

   result = FixedTimeActivityUnschedulePreparer.overlaps_any_time_block(
      TIME_10_30_AM,
      TIME_11_00_AM,
      blocks )

   assert not result


def Test_SavedItineraryHasOverlap_TestOverlappingAnimal_ExpectTrue() -> None:
   saved = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            old_likelihood=None,
            new_likelihood=100,
            start_time=TIME_10_00_AM,
            end_time=TIME_10_08_AM ),
      ],
   )
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( TIME_10_00_AM ), end_seconds=DateValues.time_value_in_seconds( TIME_10_30_AM ) ),
   ]

   result = FixedTimeActivityUnschedulePreparer.saved_itinerary_has_overlap( saved, blocks )

   assert result


def Test_SavedItineraryHasOverlap_TestNoOverlap_ExpectFalse() -> None:
   saved = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            old_likelihood=None,
            new_likelihood=100,
            start_time=TIME_10_00_AM,
            end_time=TIME_10_08_AM ),
      ],
   )
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( TIME_1_00_PM ), end_seconds=DateValues.time_value_in_seconds( TIME_1_30_PM ) ),
   ]

   result = FixedTimeActivityUnschedulePreparer.saved_itinerary_has_overlap( saved, blocks )

   assert not result


def Test_PrepareValidatedForReschedule_TestActivityBlocks_ExpectClearedGuestSchedules() -> None:
   validated = ValidatedItinerary(
      arrival_time=TIME_9_00_AM,
      departure_time=TIME_5_00_PM,
      animals=[
         AnimalDiff(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            old_likelihood=100,
            new_likelihood=100,
            start_time=DateValues.display_time_string( time( 14, 30 ) ),
            end_time=TIME_2_45_PM ),
      ],
      attractions=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[
         ItineraryEvent(
            event_type=ItineraryEventType.LUNCH,
            start_time=TIME_12_00_PM,
            end_time=TIME_12_30_PM ),
      ],
   )
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( DateValues.display_time_string( time( 14, 0 ) ) ), end_seconds=DateValues.time_value_in_seconds( TIME_2_45_PM ) ),
   ]

   result = FixedTimeActivityUnschedulePreparer.prepare_validated_for_reschedule(
      validated,
      blocks )

   assert result.animals[ Position.FIRST ].start_time is None
   assert result.animals[ Position.FIRST ].end_time is None
   assert len( result.events ) == 1


def Test_OverlapsAnyTimeBlock_TestInvalidScheduleTimes_ExpectFalse() -> None:
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( TIME_10_00_AM ), end_seconds=DateValues.time_value_in_seconds( TIME_10_30_AM ) ),
   ]

   result = FixedTimeActivityUnschedulePreparer.overlaps_any_time_block(
      None,
      None,
      blocks )

   assert not result


def Test_SavedItineraryHasOverlap_TestOverlappingAttraction_ExpectTrue() -> None:
   saved = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      attraction_rows=[
         ItineraryAttractionRecord(
            attraction=CONSERVATION_CAROUSEL,
            old_likelihood=None,
            new_likelihood=100,
            start_time=TIME_10_00_AM,
            end_time=TIME_10_15_AM ),
      ],
   )
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( TIME_10_00_AM ), end_seconds=DateValues.time_value_in_seconds( TIME_10_30_AM ) ),
   ]

   result = FixedTimeActivityUnschedulePreparer.saved_itinerary_has_overlap( saved, blocks )

   assert result


def Test_SavedItineraryHasOverlap_TestOverlappingTransportation_ExpectTrue() -> None:
   saved = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      transportation_rows=[
         ItineraryTransportationRecord(
            transportation=TestPlaces.transportation.ZOOMMOBILE,
            old_likelihood=None,
            new_likelihood=3,
            added_as_attraction=False,
            start_time=TIME_10_00_AM,
            end_time=DateValues.display_time_string( time( 10, 20 ) ) ),
      ],
   )
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( TIME_10_00_AM ), end_seconds=DateValues.time_value_in_seconds( TIME_10_30_AM ) ),
   ]

   result = FixedTimeActivityUnschedulePreparer.saved_itinerary_has_overlap( saved, blocks )

   assert result


def Test_SavedItineraryHasOverlap_TestOverlappingEvent_ExpectTrue() -> None:
   saved = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      event_rows=[
         ItineraryEventRecord(
            event_type=ItineraryEventType.LUNCH,
            start_time=TIME_10_00_AM,
            end_time=TIME_10_30_AM ),
      ],
   )
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( TIME_10_00_AM ), end_seconds=DateValues.time_value_in_seconds( TIME_10_30_AM ) ),
   ]

   result = FixedTimeActivityUnschedulePreparer.saved_itinerary_has_overlap( saved, blocks )

   assert result


def Test_PrepareValidatedForReschedule_TestAttractionAndTransportation_ExpectCleared() -> None:
   validated = ValidatedItinerary(
      arrival_time=TIME_9_00_AM,
      departure_time=TIME_5_00_PM,
      animals=[],
      attractions=[
         AttractionDiff(
            name=CONSERVATION_CAROUSEL,
            old_likelihood=100,
            new_likelihood=100,
            start_time=TIME_11_00_AM,
            end_time=DateValues.display_time_string( time( 11, 15 ) ) ),
      ],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      transportations=[
         TransportationDiff(
            name=TestPlaces.transportation.ZOOMMOBILE,
            old_likelihood=None,
            new_likelihood=3,
            start_time=TIME_1_00_PM,
            end_time=TIME_1_30_PM,
            legs=[
               ItineraryTransportationLeg(
                  from_station='A',
                  to_station='B',
                  start_time=TIME_1_00_PM,
                  end_time=TIME_1_30_PM,
                  transportation=TestPlaces.transportation.ZOOMMOBILE,
                  added_as_attraction=False ),
            ],
            added_as_attraction=False ),
      ],
   )

   result = FixedTimeActivityUnschedulePreparer.prepare_validated_for_reschedule(
      validated,
      [] )

   assert result.attractions[ Position.FIRST ].start_time is None
   assert result.attractions[ Position.FIRST ].end_time is None
   assert result.transportations[ Position.FIRST ].start_time is None
   assert result.transportations[ Position.FIRST ].end_time is None
   assert result.transportations[ Position.FIRST ].legs == []


def Test_RemoveOverlappingEvents_TestLunchOverlaps_ExpectLunchRemoved() -> None:
   validated = ValidatedItinerary(
      arrival_time=TIME_9_00_AM,
      departure_time=TIME_5_00_PM,
      animals=[],
      attractions=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[
         ItineraryEvent(
            event_type=ItineraryEventType.LUNCH,
            start_time=TIME_12_00_PM,
            end_time=TIME_12_30_PM ),
         ItineraryEvent(
            event_type=ItineraryEventType.ARRIVAL,
            start_time=TIME_9_00_AM,
            end_time=DateValues.display_time_string( time( 9, 15 ) ) ),
      ],
   )
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( TIME_12_00_PM ), end_seconds=DateValues.time_value_in_seconds( DateValues.display_time_string( time( 12, 45 ) ) ) ),
   ]

   FixedTimeActivityUnschedulePreparer.remove_overlapping_events( validated, blocks )

   assert [ event.event_type for event in validated.events ] == [ ItineraryEventType.ARRIVAL ]
