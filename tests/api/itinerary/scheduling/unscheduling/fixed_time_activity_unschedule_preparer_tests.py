from __future__ import annotations

import pytest

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_attraction_record import ItineraryAttractionRecord
from api.itinerary.data_access.itinerary_event_record import ItineraryEventRecord
from api.itinerary.data_access.itinerary_transportation_record import ItineraryTransportationRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.data_access.unschedule_itinerary_item_provider import UnscheduleItineraryItemProvider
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
from api.types import Types

def Test_OverlapsAnyTimeBlock_TestOverlappingTimes_ExpectTrue() -> None:
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( '10:00 AM' ), end_seconds=DateValues.time_value_in_seconds( '10:30 AM' ) ),
   ]

   result = FixedTimeActivityUnschedulePreparer.overlaps_any_time_block(
      '10:15 AM',
      '10:45 AM',
      blocks )

   assert result


def Test_OverlapsAnyTimeBlock_TestAdjacentTimes_ExpectFalse() -> None:
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( '10:00 AM' ), end_seconds=DateValues.time_value_in_seconds( '10:30 AM' ) ),
   ]

   result = FixedTimeActivityUnschedulePreparer.overlaps_any_time_block(
      '10:30 AM',
      '11:00 AM',
      blocks )

   assert not result


def Test_SavedItineraryHasOverlap_TestOverlappingAnimal_ExpectTrue() -> None:
   saved = SavedItinerary(
      date_value='2026-06-15',
      arrival_time='9:30 AM',
      departure_time='5:00 PM',
      animal_rows=[
         ItineraryAnimalRecord(
            species='African Lion',
            exhibit='Africa Savanna',
            old_likelihood=None,
            new_likelihood=100,
            start_time='10:00 AM',
            end_time='10:08 AM' ),
      ],
   )
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( '10:00 AM' ), end_seconds=DateValues.time_value_in_seconds( '10:30 AM' ) ),
   ]

   result = FixedTimeActivityUnschedulePreparer.saved_itinerary_has_overlap( saved, blocks )

   assert result


def Test_SavedItineraryHasOverlap_TestNoOverlap_ExpectFalse() -> None:
   saved = SavedItinerary(
      date_value='2026-06-15',
      arrival_time='9:30 AM',
      departure_time='5:00 PM',
      animal_rows=[
         ItineraryAnimalRecord(
            species='African Lion',
            exhibit='Africa Savanna',
            old_likelihood=None,
            new_likelihood=100,
            start_time='10:00 AM',
            end_time='10:08 AM' ),
      ],
   )
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( '1:00 PM' ), end_seconds=DateValues.time_value_in_seconds( '1:30 PM' ) ),
   ]

   result = FixedTimeActivityUnschedulePreparer.saved_itinerary_has_overlap( saved, blocks )

   assert not result


def Test_PrepareValidatedForReschedule_TestActivityBlocks_ExpectClearedGuestSchedules() -> None:
   validated = ValidatedItinerary(
      arrival_time='9:00 AM',
      departure_time='5:00 PM',
      animals=[
         AnimalDiff(
            species='African Lion',
            exhibit='Africa Savanna',
            old_likelihood=100,
            new_likelihood=100,
            start_time='2:30 PM',
            end_time='2:45 PM' ),
      ],
      attractions=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[
         ItineraryEvent(
            event_type=ItineraryEventType.LUNCH,
            start_time='12:00 PM',
            end_time='12:30 PM' ),
      ],
   )
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( '2:00 PM' ), end_seconds=DateValues.time_value_in_seconds( '2:45 PM' ) ),
   ]

   result = FixedTimeActivityUnschedulePreparer.prepare_validated_for_reschedule(
      validated,
      blocks )

   assert result.animals[ Position.FIRST ].start_time is None
   assert result.animals[ Position.FIRST ].end_time is None
   assert len( result.events ) == 1


def Test_OverlapsAnyTimeBlock_TestInvalidScheduleTimes_ExpectFalse() -> None:
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( '10:00 AM' ), end_seconds=DateValues.time_value_in_seconds( '10:30 AM' ) ),
   ]

   result = FixedTimeActivityUnschedulePreparer.overlaps_any_time_block(
      None,
      None,
      blocks )

   assert not result


def Test_SavedItineraryHasOverlap_TestOverlappingAttraction_ExpectTrue() -> None:
   saved = SavedItinerary(
      date_value='2026-06-15',
      arrival_time='9:30 AM',
      departure_time='5:00 PM',
      attraction_rows=[
         ItineraryAttractionRecord(
            attraction='Conservation Carousel',
            old_likelihood=None,
            new_likelihood=100,
            start_time='10:00 AM',
            end_time='10:15 AM' ),
      ],
   )
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( '10:00 AM' ), end_seconds=DateValues.time_value_in_seconds( '10:30 AM' ) ),
   ]

   result = FixedTimeActivityUnschedulePreparer.saved_itinerary_has_overlap( saved, blocks )

   assert result


def Test_SavedItineraryHasOverlap_TestOverlappingTransportation_ExpectTrue() -> None:
   saved = SavedItinerary(
      date_value='2026-06-15',
      arrival_time='9:30 AM',
      departure_time='5:00 PM',
      transportation_rows=[
         ItineraryTransportationRecord(
            transportation='Zoomobile',
            old_likelihood=None,
            new_likelihood=3,
            added_as_attraction=False,
            start_time='10:00 AM',
            end_time='10:20 AM' ),
      ],
   )
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( '10:00 AM' ), end_seconds=DateValues.time_value_in_seconds( '10:30 AM' ) ),
   ]

   result = FixedTimeActivityUnschedulePreparer.saved_itinerary_has_overlap( saved, blocks )

   assert result


def Test_SavedItineraryHasOverlap_TestOverlappingEvent_ExpectTrue() -> None:
   saved = SavedItinerary(
      date_value='2026-06-15',
      arrival_time='9:30 AM',
      departure_time='5:00 PM',
      event_rows=[
         ItineraryEventRecord(
            event_type=ItineraryEventType.LUNCH,
            start_time='10:00 AM',
            end_time='10:30 AM' ),
      ],
   )
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( '10:00 AM' ), end_seconds=DateValues.time_value_in_seconds( '10:30 AM' ) ),
   ]

   result = FixedTimeActivityUnschedulePreparer.saved_itinerary_has_overlap( saved, blocks )

   assert result


def Test_PrepareValidatedForReschedule_TestAttractionAndTransportation_ExpectCleared() -> None:
   validated = ValidatedItinerary(
      arrival_time='9:00 AM',
      departure_time='5:00 PM',
      animals=[],
      attractions=[
         AttractionDiff(
            name='Conservation Carousel',
            old_likelihood=100,
            new_likelihood=100,
            start_time='11:00 AM',
            end_time='11:15 AM' ),
      ],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      transportations=[
         TransportationDiff(
            name='Zoomobile',
            old_likelihood=None,
            new_likelihood=3,
            start_time='1:00 PM',
            end_time='1:30 PM',
            legs=[
               ItineraryTransportationLeg(
                  from_station='A',
                  to_station='B',
                  start_time='1:00 PM',
                  end_time='1:30 PM',
                  transportation='Zoomobile',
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
      arrival_time='9:00 AM',
      departure_time='5:00 PM',
      animals=[],
      attractions=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[
         ItineraryEvent(
            event_type=ItineraryEventType.LUNCH,
            start_time='12:00 PM',
            end_time='12:30 PM' ),
         ItineraryEvent(
            event_type=ItineraryEventType.ARRIVAL,
            start_time='9:00 AM',
            end_time='9:15 AM' ),
      ],
   )
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( '12:00 PM' ), end_seconds=DateValues.time_value_in_seconds( '12:45 PM' ) ),
   ]

   FixedTimeActivityUnschedulePreparer.remove_overlapping_events( validated, blocks )

   assert [ event.event_type for event in validated.events ] == [ ItineraryEventType.ARRIVAL ]


def Test_ClearOverlappingSavedSchedules_TestAllRowKinds_ExpectClearCalls(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   calls: list[ str ] = []

   monkeypatch.setattr(
      UnscheduleItineraryItemProvider,
      'clear_itinerary_animal_schedule',
      lambda cur, **kwargs: calls.append( 'animal' ) )
   monkeypatch.setattr(
      UnscheduleItineraryItemProvider,
      'clear_itinerary_attraction_schedule',
      lambda cur, **kwargs: calls.append( 'attraction' ) )
   monkeypatch.setattr(
      UnscheduleItineraryItemProvider,
      'clear_itinerary_transportation_schedule',
      lambda cur, **kwargs: calls.append( 'transportation' ) )
   monkeypatch.setattr(
      UnscheduleItineraryItemProvider,
      'delete_itinerary_event_schedule',
      lambda cur, **kwargs: calls.append( 'event' ) )

   saved = SavedItinerary(
      date_value='2026-06-15',
      arrival_time='9:30 AM',
      departure_time='5:00 PM',
      animal_rows=[
         ItineraryAnimalRecord(
            species='African Lion',
            exhibit='Africa Savanna',
            old_likelihood=None,
            new_likelihood=100,
            start_time='10:00 AM',
            end_time='10:08 AM' ),
      ],
      attraction_rows=[
         ItineraryAttractionRecord(
            attraction='Conservation Carousel',
            old_likelihood=None,
            new_likelihood=100,
            start_time='10:10 AM',
            end_time='10:20 AM' ),
      ],
      transportation_rows=[
         ItineraryTransportationRecord(
            transportation='Zoomobile',
            old_likelihood=None,
            new_likelihood=3,
            added_as_attraction=False,
            start_time='10:15 AM',
            end_time='10:45 AM' ),
      ],
      event_rows=[
         ItineraryEventRecord(
            event_type=ItineraryEventType.LUNCH,
            start_time='10:00 AM',
            end_time='10:30 AM' ),
      ],
   )
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( '10:00 AM' ), end_seconds=DateValues.time_value_in_seconds( '11:00 AM' ) ),
   ]
   cursor: Types.Cursor = object()

   FixedTimeActivityUnschedulePreparer.clear_overlapping_saved_schedules(
      cursor,
      saved,
      blocks )

   assert calls == [ 'animal', 'attraction', 'transportation', 'event' ]


def Test_ClearOverlappingSavedSchedules_TestEnclosureAnimal_ExpectEnclosureNamePassed(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   cleared_animals: list[ dict[ str, object ] ] = []

   monkeypatch.setattr(
      UnscheduleItineraryItemProvider,
      'clear_itinerary_animal_schedule',
      lambda cur, **kwargs: cleared_animals.append( kwargs ) )

   animal = ItineraryAnimalRecord(
      species='Western Lowland Gorilla',
      exhibit='African Rainforest Pavilion',
      enclosure_name='Indoor',
      start_time='10:00 AM',
      end_time='10:05 AM' )
   saved = SavedItinerary(
      date_value='2026-11-30',
      arrival_time='9:30 AM',
      departure_time='5:00 PM',
      animal_rows=[ animal ],
   )
   blocks = [
      TimeBlock( start_seconds=DateValues.time_value_in_seconds( '10:00 AM' ), end_seconds=DateValues.time_value_in_seconds( '10:30 AM' ) ),
   ]
   cursor: Types.Cursor = object()

   FixedTimeActivityUnschedulePreparer.clear_overlapping_saved_schedules(
      cursor,
      saved,
      blocks )

   assert cleared_animals == [
      {
         'species': animal.species,
         'exhibit': animal.exhibit,
         'enclosure_name': animal.enclosure_name,
      },
   ]
