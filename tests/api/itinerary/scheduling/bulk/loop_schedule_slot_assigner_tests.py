from __future__ import annotations

from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_attraction_record import ItineraryAttractionRecord
from api.itinerary.data_access.itinerary_transportation_record import ItineraryTransportationRecord
from api.itinerary.scheduling.bulk.loop_schedule_slot import LoopScheduleSlot
from api.itinerary.scheduling.bulk.loop_schedule_slot_assigner import LoopScheduleSlotAssigner
from api.itinerary.scheduling.bulk.timed_loop_schedule_stop import TimedLoopScheduleStop
from api.itinerary.scheduling.core.time_block import TimeBlock
from api.shared.calendar_dates import DateValues
from api.shared.enums.position import Position
from api.shared.operating_hours import OperatingHours
from api.types import Types

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
INDO_MALAYA_OUTDOOR = TestPlaces.exhibits.INDO_MALAYA_OUTDOOR
SPLASH_ISLAND = TestPlaces.attractions.SPLASH_ISLAND
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_12_00_PM = DateValues.display_time_string( time( 12, 0 ) )
TIME_1_00_PM = DateValues.display_time_string( time( 13, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )
TIME_9_35_AM = DateValues.display_time_string( time( 9, 35 ) )

class _RecordingSink:
   saved_calls: list[ object ] = []


   def save(
         self,
         conn: Types.Connection,
         blockers: list[ TimeBlock ],
         stop_slots: list[ LoopScheduleSlot ] ) -> bool:
      self.saved_calls.append( ( conn, blockers, stop_slots ) )
      return True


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


def _timed_stop(
      *,
      species: str,
      exhibit: str,
      enclosure_name: str | None = None,
      duration_seconds: int = 0,
      travel_before_seconds: int = 0 ) -> TimedLoopScheduleStop:
   return TimedLoopScheduleStop(
      stop=_animal_record(
         species=species,
         exhibit=exhibit,
         enclosure_name=enclosure_name ),
      duration_seconds=duration_seconds,
      travel_before_seconds=travel_before_seconds,
   )


def _seconds( schedule_time: str | None ) -> int:
   value = DateValues.time_value_in_seconds( schedule_time )
   assert value is not None

   return value


def Test_AssignContiguous_TestInterStopTravel_ExpectGapsBetweenSlots() -> None:
   stops = [
      _timed_stop(
         species=TestPlaces.animals.CHEETAH,
         exhibit=INDO_MALAYA_OUTDOOR,
         duration_seconds=300,
         travel_before_seconds=0 ),
      _timed_stop(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         duration_seconds=480,
         travel_before_seconds=540 ),
   ]
   start_seconds = _seconds( TIME_9_30_AM )
   slots, end_seconds = LoopScheduleSlotAssigner.assign_contiguous(
      stops,
      start_seconds=start_seconds )

   assert [ slot[ Position.SECOND ] for slot in slots ] == [ TIME_9_30_AM, DateValues.display_time_string( time( 9, 44 ) ) ]
   assert [ slot[ Position.THIRD ] for slot in slots ] == [ TIME_9_35_AM, DateValues.display_time_string( time( 9, 52 ) ) ]
   assert end_seconds == start_seconds + 300 + 540 + 480


def Test_AssignContiguous_TestNoTravel_ExpectFlushSlots() -> None:
   stops = [
      _timed_stop(
         species=TestPlaces.animals.CHEETAH,
         exhibit=INDO_MALAYA_OUTDOOR,
         duration_seconds=300,
         travel_before_seconds=0 ),
      _timed_stop(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         duration_seconds=480,
         travel_before_seconds=0 ),
   ]
   start_seconds = _seconds( TIME_9_30_AM )
   slots, end_seconds = LoopScheduleSlotAssigner.assign_contiguous(
      stops,
      start_seconds=start_seconds )

   assert [ slot[ Position.SECOND ] for slot in slots ] == [ TIME_9_30_AM, TIME_9_35_AM ]
   assert end_seconds == start_seconds + 300 + 480


def Test_AssignContiguous_TestZeroTravel_ExpectFlushBehavior() -> None:
   stops = [
      _timed_stop(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         duration_seconds=480,
         travel_before_seconds=0 ),
      _timed_stop(
         species=TestPlaces.animals.AFRICAN_PENGUIN,
         exhibit=AFRICA_SAVANNA,
         enclosure_name=TestPlaces.enclosures.OUTDOOR,
         duration_seconds=420,
         travel_before_seconds=0 ),
   ]
   start_seconds = _seconds( TIME_10_00_AM )
   slots, end_seconds = LoopScheduleSlotAssigner.assign_contiguous(
      stops,
      start_seconds=start_seconds )

   assert slots[ Position.SECOND ][ Position.SECOND ] == DateValues.display_time_string( time( 10, 8 ) )
   assert end_seconds == start_seconds + 480 + 420


def Test_AssignContiguousEndingBy_TestDeadline_ExpectBackwardPackedSlots() -> None:
   stops = [
      _timed_stop(
         species=TestPlaces.animals.CHEETAH,
         exhibit=INDO_MALAYA_OUTDOOR,
         duration_seconds=300,
         travel_before_seconds=0 ),
      _timed_stop(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         duration_seconds=480,
         travel_before_seconds=540 ),
   ]
   deadline_seconds = _seconds( DateValues.display_time_string( time( 11, 0 ) ) )
   assignment = LoopScheduleSlotAssigner.assign_contiguous_ending_by(
      stops,
      end_seconds=deadline_seconds )

   assert assignment is not None
   slots, end_seconds = assignment
   assert end_seconds == deadline_seconds
   assert slots[ Position.FIRST ][ Position.SECOND ] == DateValues.display_time_string( time( 10, 38 ) )
   assert slots[ Position.SECOND ][ Position.SECOND ] == DateValues.display_time_string( time( 10, 52 ) )


def Test_AssignContiguousRespectingAttractionHours_TestBeforeOpen_ExpectHeldUntilOpen() -> None:
   splash = ItineraryAttractionRecord(
      attraction=SPLASH_ISLAND,
      old_likelihood=None,
      new_likelihood=100 )
   stops = [
      TimedLoopScheduleStop(
         stop=splash,
         duration_seconds=60 * 60,
         travel_before_seconds=0 ),
   ]
   hours = OperatingHours(
      open_seconds=DateValues.time_value_in_seconds( TIME_12_00_PM ),
      close_seconds=DateValues.time_value_in_seconds( DateValues.display_time_string( time( 17, 0 ) ) ) )

   slots, end_seconds = LoopScheduleSlotAssigner.assign_contiguous_respecting_attraction_hours(
      stops,
      start_seconds=DateValues.time_value_in_seconds( TIME_10_00_AM ),
      hours_by_attraction_name={ SPLASH_ISLAND: hours } )

   assert slots == [ ( splash, TIME_12_00_PM, TIME_1_00_PM ) ]
   assert end_seconds == DateValues.time_value_in_seconds( TIME_1_00_PM )


def Test_AssignContiguousRespectingAttractionHours_TestCannotFit_ExpectEmpty() -> None:
   splash = ItineraryAttractionRecord(
      attraction=SPLASH_ISLAND,
      old_likelihood=None,
      new_likelihood=100 )
   stops = [
      TimedLoopScheduleStop(
         stop=splash,
         duration_seconds=60 * 60,
         travel_before_seconds=0 ),
   ]
   hours = OperatingHours(
      open_seconds=DateValues.time_value_in_seconds( TIME_12_00_PM ),
      close_seconds=DateValues.time_value_in_seconds( DateValues.display_time_string( time( 12, 5 ) ) ) )

   slots, end_seconds = LoopScheduleSlotAssigner.assign_contiguous_respecting_attraction_hours(
      stops,
      start_seconds=DateValues.time_value_in_seconds( TIME_12_00_PM ),
      hours_by_attraction_name={ SPLASH_ISLAND: hours } )

   assert slots == []
   assert end_seconds == DateValues.time_value_in_seconds( TIME_12_00_PM )


def Test_AssignContiguous_TestWarthogBeforeGiraffe_ExpectEndBeforeStart() -> None:
   stops = [
      _timed_stop(
         species='Warthog',
         exhibit=AFRICA_SAVANNA,
         duration_seconds=300,
         travel_before_seconds=0 ),
      _timed_stop(
         species=TestPlaces.animals.MASAI_GIRAFFE,
         exhibit=AFRICA_SAVANNA,
         enclosure_name=TestPlaces.enclosures.OUTDOOR,
         duration_seconds=480,
         travel_before_seconds=120 ),
   ]
   start_seconds = _seconds( DateValues.display_time_string( time( 11, 30 ) ) )
   slots, end_seconds = LoopScheduleSlotAssigner.assign_contiguous(
      stops,
      start_seconds=start_seconds )

   warthog_end = _seconds( slots[ Position.FIRST ][ Position.THIRD ] )
   giraffe_start = _seconds( slots[ Position.SECOND ][ Position.SECOND ] )

   assert warthog_end <= giraffe_start


def Test_DurationSecondsForStop_TestStoredCustomTimes_ExpectElapsedSeconds() -> None:
   lion = ItineraryAnimalRecord(
      species=AFRICAN_LION,
      exhibit=AFRICA_SAVANNA,
      old_likelihood=None,
      new_likelihood=100,
      start_time=TIME_10_00_AM,
      end_time=DateValues.display_time_string( time( 10, 20 ) ),
   )

   duration_seconds = LoopScheduleSlotAssigner.duration_seconds_for_stop(
      sqlite3.connect( ':memory:' ),
      lion )

   assert duration_seconds == 20 * 60


def Test_DurationSecondsForStop_TestUnscheduledAnimal_ExpectDefaultDuration(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   lion = ItineraryAnimalRecord(
      species=AFRICAN_LION,
      exhibit=AFRICA_SAVANNA,
      old_likelihood=None,
      new_likelihood=100,
   )

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.loop_schedule_slot_assigner.ItineraryDefaultDurationProvider.fetch_enclosure_viewing_default_duration_seconds',
      lambda conn, species, exhibit, enclosure_name: 5 * 60 )

   duration_seconds = LoopScheduleSlotAssigner.duration_seconds_for_stop(
      sqlite3.connect( ':memory:' ),
      lion )

   assert duration_seconds == 5 * 60


def Test_PrepareStops_TestInterStopTravelAndDurations_ExpectTimedStops(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   first = _animal_record( species=TestPlaces.animals.CHEETAH, exhibit=INDO_MALAYA_OUTDOOR )
   second = _animal_record( species=AFRICAN_LION, exhibit=AFRICA_SAVANNA )
   duration_by_stop = {
      id( first ): 300,
      id( second ): 480,
   }
   travel_by_stops = {
      id( first ): 0,
      id( second ): 540,
   }

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.loop_schedule_slot_assigner.LoopUnitTravelTimeCalculator.inter_stop_seconds',
      lambda walk_graph, stops, *, adjacency=None: [
         travel_by_stops[ id( stop ) ]
         for stop in stops
      ] )
   monkeypatch.setattr(
      LoopScheduleSlotAssigner,
      'duration_seconds_for_stop',
      lambda conn, stop: duration_by_stop.get( id( stop ) ) )

   prepared = LoopScheduleSlotAssigner.prepare_stops(
      object(),
      object(),
      [ first, second ] )

   assert prepared is not None
   assert [ stop.duration_seconds for stop in prepared ] == [ 300, 480 ]
   assert [ stop.travel_before_seconds for stop in prepared ] == [ 0, 540 ]


def Test_PrepareStops_TestMissingDuration_ExpectNone(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   animal = _animal_record( species=TestPlaces.animals.CHEETAH, exhibit=INDO_MALAYA_OUTDOOR )

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.loop_schedule_slot_assigner.LoopUnitTravelTimeCalculator.inter_stop_seconds',
      lambda walk_graph, stops, *, adjacency=None: [ 0 ] )
   monkeypatch.setattr(
      LoopScheduleSlotAssigner,
      'duration_seconds_for_stop',
      lambda conn, stop: None )

   result = LoopScheduleSlotAssigner.prepare_stops(
      object(),
      object(),
      [ animal ] )

   assert result is None


def Test_DefaultDurationSecondsForStop_TestAttraction_ExpectAttractionDefault(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   splash = ItineraryAttractionRecord(
      attraction=SPLASH_ISLAND,
      old_likelihood=None,
      new_likelihood=100 )

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.loop_schedule_slot_assigner.ItineraryDefaultDurationProvider.fetch_attraction_default_duration_seconds',
      lambda conn, attraction: 45 * 60 )

   result = LoopScheduleSlotAssigner.default_duration_seconds_for_stop(
      object(),
      splash )

   assert result == 45 * 60


def Test_DefaultDurationSecondsForStop_TestTransportation_ExpectTransportDefault(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   zoomobile = ItineraryTransportationRecord(
      transportation=TestPlaces.transportation.ZOOMMOBILE,
      added_as_attraction=True,
      old_likelihood=None,
      new_likelihood=100 )

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.loop_schedule_slot_assigner.TransportationDefaultDurationResolver.resolve',
      lambda conn, transportation: 60 * 60 )

   result = LoopScheduleSlotAssigner.default_duration_seconds_for_stop(
      object(),
      zoomobile )

   assert result == 60 * 60


def Test_AssignContiguousRespectingAttractionHours_TestInvalidTimeKey_ExpectEmpty(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   splash = ItineraryAttractionRecord(
      attraction=SPLASH_ISLAND,
      old_likelihood=None,
      new_likelihood=100 )
   stops = [
      TimedLoopScheduleStop(
         stop=splash,
         duration_seconds=60 * 60,
         travel_before_seconds=0 ),
   ]

   monkeypatch.setattr(
      DateValues,
      'schedule_time_key_from_seconds',
      lambda seconds: None )

   slots, end_seconds = LoopScheduleSlotAssigner.assign_contiguous_respecting_attraction_hours(
      stops,
      start_seconds=DateValues.time_value_in_seconds( TIME_10_00_AM ),
      hours_by_attraction_name=None )

   assert slots == []
   assert end_seconds == DateValues.time_value_in_seconds( TIME_10_00_AM )


def Test_AssignContiguousEndingBy_TestNegativeStart_ExpectNone() -> None:
   stops = [
      _timed_stop(
         species=TestPlaces.animals.CHEETAH,
         exhibit=INDO_MALAYA_OUTDOOR,
         duration_seconds=300,
         travel_before_seconds=0 ),
   ]

   result = LoopScheduleSlotAssigner.assign_contiguous_ending_by(
      stops,
      end_seconds=0 )

   assert result is None


def Test_AssignContiguousEndingBy_TestSegmentOverflow_ExpectNone(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   stops = [
      _timed_stop(
         species=TestPlaces.animals.CHEETAH,
         exhibit=INDO_MALAYA_OUTDOOR,
         duration_seconds=300,
         travel_before_seconds=0 ),
   ]

   monkeypatch.setattr(
      LoopScheduleSlotAssigner,
      'assign_contiguous',
      lambda stops, *, start_seconds: ( [], start_seconds + 400 ) )

   result = LoopScheduleSlotAssigner.assign_contiguous_ending_by(
      stops,
      end_seconds=300 )

   assert result is None


def Test_Save_TestDefaultSlotSink_ExpectDelegates(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _RecordingSink.saved_calls = []

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.loop_schedule_slot_assigner.LoopScheduleSlotSink',
      _RecordingSink )

   result = LoopScheduleSlotAssigner.save(
      object(),
      [],
      [] )

   assert result is True
   assert len( _RecordingSink.saved_calls ) == 1
