from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_attraction_record import ItineraryAttractionRecord
from api.itinerary.routing.itinerary_stop import ItineraryStop
from api.itinerary.routing.loop_schedule_pin import LoopSchedulePin
from api.itinerary.scheduling.bulk.loop_pin_gap_step import LoopPinGapStep
import api.itinerary.scheduling.bulk.loop_pin_segment_splitter as loop_pin_segment_splitter_module
from api.itinerary.scheduling.bulk.loop_pin_segment_splitter import LoopPinSegmentSplitter
from api.itinerary.scheduling.bulk.loop_pin_stop_segment import LoopPinStopSegment
from api.itinerary.scheduling.bulk.loop_schedule_stop import LoopScheduleStop
from api.shared.calendar_dates import DateValues
from api.shared.enums import Position, ScheduleItemKind
from api.walk_graph.domain.master_route_loop import MasterRouteLoop
from api.walk_graph.domain.master_route_loop import ONE_WAY_LOOP_TRAVERSAL
from api.walk_graph.domain.viewing_spot_reference import ViewingSpotReference
from api.walk_graph.master_route_provider import MasterRouteProvider

AFRICAN_PENGUIN = TestPlaces.animals.AFRICAN_PENGUIN
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
AMERICAN_ALLIGATOR = 'American Alligator'
AMERICAS_PAVILION = TestPlaces.exhibits.AMERICAS_PAVILION
AMUR_TIGER = TestPlaces.animals.AMUR_TIGER
AUSTRALASIA_OUTDOOR = TestPlaces.exhibits.AUSTRALASIA_OUTDOOR
EURASIA_WILDS = TestPlaces.exhibits.EURASIA_WILDS
KANGAROO_WALK_THRU = TestPlaces.attractions.KANGAROO_WALK_THRU
NORTH_AMERICAN_RIVER_OTTER = 'North American River Otter'
SPOTTED_HYENA = 'Spotted Hyena'
TIME_1_00_PM = DateValues.display_time_string( time( 13, 0 ) )
TIME_1_30_PM = DateValues.display_time_string( time( 13, 30 ) )
TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )
TIME_2_30_PM = DateValues.display_time_string( time( 14, 30 ) )
WESTERN_GREY_KANGAROO = TestPlaces.animals.WESTERN_GREY_KANGAROO

AFRICA_LOOP_ID = 'africa_savanna_canadian_domain'
AUSTRALASIA_LOOP_ID = 'australasia'
AMERICAS_LOOP_ID = 'americas_pavilion'

HYENA_PIN_BOUNDARY = 5
GRIZZLY_ENCOUNTER_PIN_BOUNDARY = 6
KANGAROO_PIN_BOUNDARY = 43
OTTER_PIN_BOUNDARY = 11

VIEWING_SPOT_INDEX_BY_ANIMAL = {
   ( AFRICAN_PENGUIN, AFRICA_SAVANNA, TestPlaces.enclosures.OUTDOOR ): 3,
   ( SPOTTED_HYENA, AFRICA_SAVANNA, None ): 5,
   ( TestPlaces.animals.CHEETAH, AFRICA_SAVANNA, None ): 20,
   ( WESTERN_GREY_KANGAROO, AUSTRALASIA_OUTDOOR, None ): 43,
   ( AMUR_TIGER, EURASIA_WILDS, None ): 45,
   ( NORTH_AMERICAN_RIVER_OTTER, AMERICAS_PAVILION, TestPlaces.enclosures.OUTDOOR ): 3,
   ( NORTH_AMERICAN_RIVER_OTTER, AMERICAS_PAVILION, TestPlaces.enclosures.INDOOR ): 11,
   ( AMERICAN_ALLIGATOR, AMERICAS_PAVILION, None ): 12,
}

VIEWING_SPOT_INDEX_BY_ATTRACTION = {
   KANGAROO_WALK_THRU: 44,
}


def _animal_record(
      *,
      species: str,
      exhibit: str,
      enclosure_name: str | None = None ) -> ItineraryAnimalRecord:
   return ItineraryAnimalRecord(
      species=species,
      exhibit=exhibit,
      enclosure_name=enclosure_name,
      old_likelihood=None,
      new_likelihood=100,
   )


def _attraction_record( name: str ) -> ItineraryAttractionRecord:
   return ItineraryAttractionRecord(
      attraction=name,
      old_likelihood=None,
      new_likelihood=100 )


def _hyena_loop_pin() -> LoopSchedulePin:
   return LoopSchedulePin(
      loop_id=AFRICA_LOOP_ID,
      viewing_spot_index=HYENA_PIN_BOUNDARY,
      stop=ItineraryStop(
         schedule_item_kind=ScheduleItemKind.GUARDIANS_TALK,
         item_key=SPOTTED_HYENA,
         walk_node_ids=( 'v-0000', ),
         is_fixed_time=True,
         start_time=TIME_1_00_PM,
         end_time=TIME_1_30_PM ),
      start_seconds=46800,
      end_seconds=48600,
   )


def _grizzly_encounter_loop_pin() -> LoopSchedulePin:
   return LoopSchedulePin(
      loop_id=AFRICA_LOOP_ID,
      viewing_spot_index=GRIZZLY_ENCOUNTER_PIN_BOUNDARY,
      stop=ItineraryStop(
         schedule_item_kind=ScheduleItemKind.WILD_ENCOUNTER,
         item_key=TestPlaces.animals.GRIZZLY_BEAR,
         walk_node_ids=( 'v-0000', ),
         is_fixed_time=True,
         start_time=TIME_1_00_PM,
         end_time=DateValues.display_time_string( time( 13, 45 ) ) ),
      start_seconds=46800,
      end_seconds=49500,
   )


def _otter_loop_pin() -> LoopSchedulePin:
   return LoopSchedulePin(
      loop_id=AMERICAS_LOOP_ID,
      viewing_spot_index=OTTER_PIN_BOUNDARY,
      stop=ItineraryStop(
         schedule_item_kind=ScheduleItemKind.GUARDIANS_TALK,
         item_key=NORTH_AMERICAN_RIVER_OTTER,
         walk_node_ids=( 'v-0000', ),
         is_fixed_time=True,
         start_time=TIME_2_00_PM,
         end_time=TIME_2_30_PM ),
      start_seconds=DateValues.time_value_in_seconds( TIME_2_00_PM ),
      end_seconds=DateValues.time_value_in_seconds( TIME_2_30_PM ),
   )


def _viewing_spot_index_for_stop(
      loop_id: str,
      stop: LoopScheduleStop.Stop,
      ) -> int | None:
   if isinstance( stop, ItineraryAnimalRecord ):
      return VIEWING_SPOT_INDEX_BY_ANIMAL.get(
         ( stop.species, stop.exhibit, stop.enclosure_name ) )

   if isinstance( stop, ItineraryAttractionRecord ):
      return VIEWING_SPOT_INDEX_BY_ATTRACTION.get( stop.attraction )

   return None


@pytest.fixture
def stub_viewing_spot_indexes( monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      LoopPinSegmentSplitter,
      'viewing_spot_index_for_stop',
      _viewing_spot_index_for_stop )


def Test_SegmentIndexForViewingSpot_TestBoundaries_ExpectBeforeAndAfterSegments() -> None:
   result = LoopPinSegmentSplitter.segment_index_for_viewing_spot(
      3,
      pin_boundaries=[ HYENA_PIN_BOUNDARY ] )

   assert result == 0
   result = LoopPinSegmentSplitter.segment_index_for_viewing_spot(
      HYENA_PIN_BOUNDARY,
      pin_boundaries=[ HYENA_PIN_BOUNDARY ] )

   assert result == 0
   result = LoopPinSegmentSplitter.segment_index_for_viewing_spot(
      20,
      pin_boundaries=[ HYENA_PIN_BOUNDARY ] )

   assert result == 1
   result = LoopPinSegmentSplitter.segment_index_for_viewing_spot(
      None,
      pin_boundaries=[ HYENA_PIN_BOUNDARY ] )

   assert result == 1


def Test_SplitStops_TestSavannaAnimals_ExpectPenguinBeforePin(
      stub_viewing_spot_indexes: None ) -> None:
   loop_pin = _hyena_loop_pin()
   penguin = _animal_record(
      species=AFRICAN_PENGUIN,
      exhibit=AFRICA_SAVANNA,
      enclosure_name=TestPlaces.enclosures.OUTDOOR,
   )
   cheetah = _animal_record(
      species=TestPlaces.animals.CHEETAH,
      exhibit=AFRICA_SAVANNA,
   )

   segments = LoopPinSegmentSplitter.split_stops(
      [ cheetah, penguin ],
      loop_id=AFRICA_LOOP_ID,
      loop_pins=[ loop_pin ],
   )

   assert [ animal.species for animal in segments[ Position.FIRST ] ] == [ AFRICAN_PENGUIN ]
   assert [ animal.species for animal in segments[ Position.SECOND ] ] == [ TestPlaces.animals.CHEETAH ]


def Test_ScheduleSteps_TestSavannaAnimals_ExpectSegmentsAndGap(
      stub_viewing_spot_indexes: None ) -> None:
   loop_pin = _hyena_loop_pin()
   penguin = _animal_record(
      species=AFRICAN_PENGUIN,
      exhibit=AFRICA_SAVANNA,
      enclosure_name=TestPlaces.enclosures.OUTDOOR,
   )
   cheetah = _animal_record(
      species=TestPlaces.animals.CHEETAH,
      exhibit=AFRICA_SAVANNA,
   )
   window_end_seconds = 61200

   steps = LoopPinSegmentSplitter.schedule_steps(
      [ penguin, cheetah ],
      loop_id=AFRICA_LOOP_ID,
      loop_pins=[ loop_pin ],
      window_end_seconds=window_end_seconds,
   )

   assert len( steps ) == 3
   assert isinstance( steps[ Position.FIRST ], LoopPinStopSegment )
   assert [ animal.species for animal in steps[ Position.FIRST ].stops ] == [ AFRICAN_PENGUIN ]
   assert steps[ Position.FIRST ].end_before_seconds == loop_pin.start_seconds
   assert steps[ Position.FIRST ].anchor_at_end is True
   assert isinstance( steps[ Position.SECOND ], LoopPinGapStep )
   assert steps[ Position.SECOND ].loop_pin is loop_pin
   assert isinstance( steps[ Position.THIRD ], LoopPinStopSegment )
   assert [ animal.species for animal in steps[ Position.THIRD ].stops ] == [ TestPlaces.animals.CHEETAH ]
   assert steps[ Position.THIRD ].end_before_seconds == window_end_seconds
   assert steps[ Position.THIRD ].anchor_at_end is False
   assert steps[ Position.FIRST ].end_before_seconds <= loop_pin.start_seconds
   assert loop_pin.start_seconds < loop_pin.end_seconds


def Test_SplitStops_TestWovenAttraction_ExpectPostPinAttractionAndAnimal(
      stub_viewing_spot_indexes: None ) -> None:
   kangaroo = _animal_record(
      species=WESTERN_GREY_KANGAROO,
      exhibit=AUSTRALASIA_OUTDOOR,
   )
   walk_thru = _attraction_record( KANGAROO_WALK_THRU )
   tiger = _animal_record(
      species=AMUR_TIGER,
      exhibit=EURASIA_WILDS,
   )
   loop_pin = LoopSchedulePin(
      loop_id=AUSTRALASIA_LOOP_ID,
      viewing_spot_index=KANGAROO_PIN_BOUNDARY,
      stop=ItineraryStop(
         schedule_item_kind=ScheduleItemKind.GUARDIANS_TALK,
         item_key=WESTERN_GREY_KANGAROO,
         walk_node_ids=( 'v-0000', ),
         is_fixed_time=True,
         start_time=TIME_1_00_PM,
         end_time=TIME_1_30_PM ),
      start_seconds=46800,
      end_seconds=48600,
   )

   segments = LoopPinSegmentSplitter.split_stops(
      [ kangaroo, walk_thru, tiger ],
      loop_id=AUSTRALASIA_LOOP_ID,
      loop_pins=[ loop_pin ],
   )

   assert [
      stop.attraction
      if isinstance( stop, ItineraryAttractionRecord )
      else stop.species
      for stop in segments[ Position.FIRST ]
   ] == [ WESTERN_GREY_KANGAROO ]
   assert [
      stop.attraction
      if isinstance( stop, ItineraryAttractionRecord )
      else stop.species
      for stop in segments[ Position.SECOND ]
   ] == [ KANGAROO_WALK_THRU, AMUR_TIGER ]


def Test_SplitStops_TestGrizzlyEncounterPin_ExpectHyenaBeforeAndCheetahAfter(
      stub_viewing_spot_indexes: None ) -> None:
   loop_pin = _grizzly_encounter_loop_pin()
   hyena = _animal_record(
      species=SPOTTED_HYENA,
      exhibit=AFRICA_SAVANNA,
   )
   cheetah = _animal_record(
      species=TestPlaces.animals.CHEETAH,
      exhibit=AFRICA_SAVANNA,
   )

   segments = LoopPinSegmentSplitter.split_stops(
      [ hyena, cheetah ],
      loop_id=AFRICA_LOOP_ID,
      loop_pins=[ loop_pin ],
   )

   assert [ animal.species for animal in segments[ Position.FIRST ] ] == [ SPOTTED_HYENA ]
   assert [ animal.species for animal in segments[ Position.SECOND ] ] == [ TestPlaces.animals.CHEETAH ]


def Test_ScheduleSteps_TestGrizzlyEncounterPin_ExpectSegmentsAndGap(
      stub_viewing_spot_indexes: None ) -> None:
   loop_pin = _grizzly_encounter_loop_pin()
   hyena = _animal_record(
      species=SPOTTED_HYENA,
      exhibit=AFRICA_SAVANNA,
   )
   cheetah = _animal_record(
      species=TestPlaces.animals.CHEETAH,
      exhibit=AFRICA_SAVANNA,
   )
   window_end_seconds = 61200

   steps = LoopPinSegmentSplitter.schedule_steps(
      [ hyena, cheetah ],
      loop_id=AFRICA_LOOP_ID,
      loop_pins=[ loop_pin ],
      window_end_seconds=window_end_seconds,
   )

   assert len( steps ) == 3
   assert isinstance( steps[ Position.FIRST ], LoopPinStopSegment )
   assert [ animal.species for animal in steps[ Position.FIRST ].stops ] == [ SPOTTED_HYENA ]
   assert steps[ Position.FIRST ].end_before_seconds == loop_pin.start_seconds
   assert isinstance( steps[ Position.SECOND ], LoopPinGapStep )
   assert steps[ Position.SECOND ].loop_pin is loop_pin
   assert isinstance( steps[ Position.THIRD ], LoopPinStopSegment )
   assert [ animal.species for animal in steps[ Position.THIRD ].stops ] == [ TestPlaces.animals.CHEETAH ]
   assert steps[ Position.FIRST ].end_before_seconds <= loop_pin.start_seconds
   assert loop_pin.end_seconds < window_end_seconds


def Test_SplitStops_TestOtterTalkPin_ExpectBeforeAndAfterSegments(
      stub_viewing_spot_indexes: None ) -> None:
   loop_pin = _otter_loop_pin()
   outdoor_otter = _animal_record(
      species=NORTH_AMERICAN_RIVER_OTTER,
      exhibit=AMERICAS_PAVILION,
      enclosure_name=TestPlaces.enclosures.OUTDOOR,
   )
   alligator = _animal_record(
      species=AMERICAN_ALLIGATOR,
      exhibit=AMERICAS_PAVILION,
   )

   segments = LoopPinSegmentSplitter.split_stops(
      [ outdoor_otter, alligator ],
      loop_id=AMERICAS_LOOP_ID,
      loop_pins=[ loop_pin ],
   )

   assert [ animal.species for animal in segments[ Position.FIRST ] ] == [ NORTH_AMERICAN_RIVER_OTTER ]
   assert [ animal.species for animal in segments[ Position.SECOND ] ] == [ AMERICAN_ALLIGATOR ]


def Test_ScheduleSteps_TestOtterTalkPin_ExpectSegmentsAndGap(
      stub_viewing_spot_indexes: None ) -> None:
   loop_pin = _otter_loop_pin()
   outdoor_otter = _animal_record(
      species=NORTH_AMERICAN_RIVER_OTTER,
      exhibit=AMERICAS_PAVILION,
      enclosure_name=TestPlaces.enclosures.OUTDOOR,
   )
   alligator = _animal_record(
      species=AMERICAN_ALLIGATOR,
      exhibit=AMERICAS_PAVILION,
   )
   window_end_seconds = DateValues.time_value_in_seconds( DateValues.display_time_string( time( 17, 0 ) ) )

   steps = LoopPinSegmentSplitter.schedule_steps(
      [ outdoor_otter, alligator ],
      loop_id=AMERICAS_LOOP_ID,
      loop_pins=[ loop_pin ],
      window_end_seconds=window_end_seconds,
   )

   assert len( steps ) == 3
   assert isinstance( steps[ Position.FIRST ], LoopPinStopSegment )
   assert [ animal.species for animal in steps[ Position.FIRST ].stops ] == [ NORTH_AMERICAN_RIVER_OTTER ]
   assert steps[ Position.FIRST ].end_before_seconds == loop_pin.start_seconds
   assert isinstance( steps[ Position.SECOND ], LoopPinGapStep )
   assert steps[ Position.SECOND ].loop_pin is loop_pin
   assert isinstance( steps[ Position.THIRD ], LoopPinStopSegment )
   assert [ animal.species for animal in steps[ Position.THIRD ].stops ] == [ AMERICAN_ALLIGATOR ]
   assert steps[ Position.FIRST ].end_before_seconds <= loop_pin.start_seconds
   assert loop_pin.end_seconds < window_end_seconds


def Test_AnimalsBeforeFirstPin_TestEmptySegments_ExpectEmpty(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      LoopPinSegmentSplitter,
      'split_stops',
      lambda *_args, **_kwargs: [] )

   result = LoopPinSegmentSplitter.animals_before_first_pin(
      [],
      loop_id=AFRICA_LOOP_ID,
      loop_pins=[ _hyena_loop_pin() ],
   )

   assert result == []


def Test_AnimalsBeforeFirstPin_TestStopsBeforePin_ExpectFirstSegment(
      stub_viewing_spot_indexes: None ) -> None:
   loop_pin = _hyena_loop_pin()
   penguin = _animal_record(
      species=AFRICAN_PENGUIN,
      exhibit=AFRICA_SAVANNA,
      enclosure_name=TestPlaces.enclosures.OUTDOOR,
   )

   result = LoopPinSegmentSplitter.animals_before_first_pin(
      [ penguin ],
      loop_id=AFRICA_LOOP_ID,
      loop_pins=[ loop_pin ],
   )

   assert result == [ penguin ]


def Test_ViewingSpotIndexForStop_TestRealMasterRoute_ExpectResolvedIndex() -> None:
   penguin = _animal_record(
      species=AFRICAN_PENGUIN,
      exhibit=AFRICA_SAVANNA,
      enclosure_name=TestPlaces.enclosures.OUTDOOR,
   )

   result = LoopPinSegmentSplitter.viewing_spot_index_for_stop(
      AFRICA_LOOP_ID,
      penguin,
   )

   assert result == 2


def Test_ViewingSpotIndexForStop_TestStopNotOnLoop_ExpectNone() -> None:
   kangaroo = _animal_record(
      species=WESTERN_GREY_KANGAROO,
      exhibit=AUSTRALASIA_OUTDOOR,
   )

   result = LoopPinSegmentSplitter.viewing_spot_index_for_stop(
      AFRICA_LOOP_ID,
      kangaroo,
   )

   assert result is None


def Test_ViewingSpotIndexForStop_TestUnknownLoopId_ExpectNone() -> None:
   penguin = _animal_record(
      species=AFRICAN_PENGUIN,
      exhibit=AFRICA_SAVANNA,
      enclosure_name=TestPlaces.enclosures.OUTDOOR,
   )

   result = LoopPinSegmentSplitter.viewing_spot_index_for_stop(
      'unknown_loop_id',
      penguin,
   )

   assert result is None


def Test_ViewingSpotIndexForStop_TestDuplicateMatchingIndexes_ExpectMinimum(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   penguin = _animal_record(
      species=AFRICAN_PENGUIN,
      exhibit=AFRICA_SAVANNA,
      enclosure_name=TestPlaces.enclosures.OUTDOOR,
   )
   duplicate_loop = MasterRouteLoop(
      loop_id='duplicate_loop',
      name='Duplicate Loop',
      traversal=ONE_WAY_LOOP_TRAVERSAL,
      viewing_spots=[
         ViewingSpotReference(
            species=AFRICAN_PENGUIN,
            exhibit=AFRICA_SAVANNA,
            name=TestPlaces.enclosures.OUTDOOR ),
         ViewingSpotReference(
            species=AFRICAN_PENGUIN,
            exhibit=AFRICA_SAVANNA,
            name=TestPlaces.enclosures.OUTDOOR ),
      ],
   )
   loops = dict( MasterRouteProvider.loops_by_id() )
   loops[ 'duplicate_loop' ] = duplicate_loop
   monkeypatch.setattr(
      loop_pin_segment_splitter_module.MasterRouteProvider,
      'loops_by_id',
      classmethod( lambda cls: loops ) )

   result = LoopPinSegmentSplitter.viewing_spot_index_for_stop(
      'duplicate_loop',
      penguin,
   )

   assert result == 0
