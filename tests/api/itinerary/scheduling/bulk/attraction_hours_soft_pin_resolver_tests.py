from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_attraction_record import ItineraryAttractionRecord
from api.itinerary.routing.attraction_hours_soft_pin import AttractionHoursSoftPin
from api.itinerary.routing.itinerary_schedule_window import ItineraryScheduleWindow
from api.itinerary.scheduling.bulk.attraction_hours_soft_pin_resolver import AttractionHoursSoftPinResolver
from api.itinerary.scheduling.bulk.loop_schedule_unit import LoopScheduleUnit
from api.shared.calendar_dates import DateValues
from api.shared.enums.position import Position
from api.shared.operating_hours import OperatingHours

DATE_2026_06_20 = DateValues.date_key_string( date( 2026, 6, 20 ) )
SPLASH_ISLAND = TestPlaces.attractions.SPLASH_ISLAND
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_12_00_PM = DateValues.display_time_string( time( 12, 0 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_6_00_PM = DateValues.display_time_string( time( 18, 0 ) )
TIME_7_00_PM = DateValues.display_time_string( time( 19, 0 ) )
TIME_9_00_AM = DateValues.display_time_string( time( 9, 0 ) )

def _loop_unit(
      loop_id: str | None,
      stops: list,
   ) -> LoopScheduleUnit:
   return LoopScheduleUnit(
      loop_id=loop_id,
      stops=stops,
      entry_walk_node_id=None,
      exit_walk_node_id=None,
      side_cluster_id=None,
      loop_index_in_side_cluster=None,
      traversal=None )


def Test_Resolve_TestInvalidVisitDate_ExpectEmpty() -> None:
   result = AttractionHoursSoftPinResolver.resolve(
      object(),
      attractions=[],
      loop_units=[],
      visit_date=None,
      zoo_operating_hours=OperatingHours(
         open_seconds=DateValues.time_value_in_seconds( TIME_9_00_AM ),
         close_seconds=DateValues.time_value_in_seconds( TIME_7_00_PM ) ) )

   assert result == []


def Test_AttachToWindows_TestNoPins_ExpectSameWindows() -> None:
   windows = [
      ItineraryScheduleWindow(
         start_seconds=DateValues.time_value_in_seconds( TIME_9_00_AM ),
         end_seconds=DateValues.time_value_in_seconds( TIME_12_00_PM ) ),
   ]

   result = AttractionHoursSoftPinResolver.attach_to_windows(
      windows,
      [] )

   assert result is windows


def Test_AttachToWindows_TestOverlappingPins_ExpectFilteredByWindow() -> None:
   soft_pin = AttractionHoursSoftPin(
      loop_id='zoomobile',
      viewing_spot_index=0,
      attraction_name=TestPlaces.transportation.ZOOMMOBILE,
      open_seconds=DateValues.time_value_in_seconds( TIME_10_00_AM ),
      close_seconds=DateValues.time_value_in_seconds( TIME_6_00_PM ) )
   morning = ItineraryScheduleWindow(
      start_seconds=DateValues.time_value_in_seconds( TIME_9_00_AM ),
      end_seconds=DateValues.time_value_in_seconds( TIME_10_00_AM ) )
   afternoon = ItineraryScheduleWindow(
      start_seconds=DateValues.time_value_in_seconds( DateValues.display_time_string( time( 11, 0 ) ) ),
      end_seconds=DateValues.time_value_in_seconds( DateValues.display_time_string( time( 15, 0 ) ) ) )

   attached = AttractionHoursSoftPinResolver.attach_to_windows(
      [ morning, afternoon ],
      [ soft_pin ] )

   assert attached[ Position.FIRST ].attraction_hours_soft_pins == []
   assert attached[ Position.SECOND ].attraction_hours_soft_pins == [ soft_pin ]


def Test_LoopIdByAttractionName_TestMixedStops_ExpectMappedAttractionLoop() -> None:
   animal = ItineraryAnimalRecord(
      species='Capybara',
      exhibit=TestPlaces.exhibits.AMERICAS_OUTDOOR_MAYAN_TEMPLE_RUINS )
   attraction = ItineraryAttractionRecord(
      attraction=TestPlaces.transportation.ZOOMMOBILE,
      old_likelihood=None,
      new_likelihood=100 )

   loop_ids = AttractionHoursSoftPinResolver._loop_id_by_attraction_name(
      [
         _loop_unit( None, [ attraction ] ),
         _loop_unit( 'zoomobile', [ animal, attraction ] ),
      ] )

   assert loop_ids == { TestPlaces.transportation.ZOOMMOBILE: 'zoomobile' }


def Test_StopsBefore_TestUnknownLoop_ExpectEmpty() -> None:
   soft_pin = AttractionHoursSoftPin(
      loop_id='unknown-loop',
      viewing_spot_index=2,
      attraction_name=TestPlaces.transportation.ZOOMMOBILE,
      open_seconds=DateValues.time_value_in_seconds( TIME_10_00_AM ),
      close_seconds=DateValues.time_value_in_seconds( TIME_6_00_PM ) )
   attraction = ItineraryAttractionRecord(
      attraction=TestPlaces.transportation.ZOOMMOBILE,
      old_likelihood=None,
      new_likelihood=100 )

   result = AttractionHoursSoftPinResolver.stops_before(
      [ attraction ],
      loop_id='unknown-loop',
      soft_pin=soft_pin )

   assert result == []


def Test_Resolve_TestAttractionNotOnLoop_ExpectEmpty() -> None:
   soft_pins = AttractionHoursSoftPinResolver.resolve(
      object(),
      attractions=[
         ItineraryAttractionRecord(
            attraction=TestPlaces.transportation.ZOOMMOBILE,
            old_likelihood=None,
            new_likelihood=100 ),
      ],
      loop_units=[],
      visit_date=DATE_2026_06_20,
      zoo_operating_hours=OperatingHours(
         open_seconds=DateValues.time_value_in_seconds( TIME_9_00_AM ),
         close_seconds=DateValues.time_value_in_seconds( TIME_7_00_PM ) ) )

   assert soft_pins == []


def Test_Resolve_TestSplashOnLoopWithHours_ExpectSoftPin(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   splash = ItineraryAttractionRecord(
      attraction=SPLASH_ISLAND,
      old_likelihood=None,
      new_likelihood=100 )
   hours = OperatingHours(
      open_seconds=DateValues.time_value_in_seconds( TIME_12_00_PM ),
      close_seconds=DateValues.time_value_in_seconds( TIME_5_00_PM ) )
   loop_units = [
      _loop_unit(
         'splash',
         [ splash ] ),
   ]

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.attraction_hours_soft_pin_resolver.AttractionOperatingHoursResolver.fetch_configured_operating_hours_seconds',
      lambda conn, attraction, *, visit_date, zoo_operating_hours: hours )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.attraction_hours_soft_pin_resolver.LoopPinSegmentSplitter.viewing_spot_index_for_stop',
      lambda loop_id, stop: 0 )

   soft_pins = AttractionHoursSoftPinResolver.resolve(
      object(),
      attractions=[ splash ],
      loop_units=loop_units,
      visit_date=DATE_2026_06_20,
      zoo_operating_hours=OperatingHours(
         open_seconds=DateValues.time_value_in_seconds( TIME_9_00_AM ),
         close_seconds=DateValues.time_value_in_seconds( TIME_7_00_PM ) ) )

   assert soft_pins == [
      AttractionHoursSoftPin(
         loop_id='splash',
         viewing_spot_index=0,
         attraction_name=SPLASH_ISLAND,
         open_seconds=DateValues.time_value_in_seconds( TIME_12_00_PM ),
         close_seconds=DateValues.time_value_in_seconds( TIME_5_00_PM ) ),
   ]


def Test_Resolve_TestHoursClosedOrInvalid_ExpectEmpty(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   splash = ItineraryAttractionRecord(
      attraction=SPLASH_ISLAND,
      old_likelihood=None,
      new_likelihood=100 )

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.attraction_hours_soft_pin_resolver.AttractionOperatingHoursResolver.fetch_configured_operating_hours_seconds',
      lambda conn, attraction, *, visit_date, zoo_operating_hours: OperatingHours(
         open_seconds=DateValues.time_value_in_seconds( TIME_12_00_PM ),
         close_seconds=DateValues.time_value_in_seconds( TIME_12_00_PM ) ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.attraction_hours_soft_pin_resolver.LoopPinSegmentSplitter.viewing_spot_index_for_stop',
      lambda loop_id, stop: 0 )

   result = AttractionHoursSoftPinResolver.resolve(
      object(),
      attractions=[ splash ],
      loop_units=[ _loop_unit( 'splash', [ splash ] ) ],
      visit_date=DATE_2026_06_20,
      zoo_operating_hours=OperatingHours(
         open_seconds=DateValues.time_value_in_seconds( TIME_9_00_AM ),
         close_seconds=DateValues.time_value_in_seconds( TIME_7_00_PM ) ) )

   assert result == []

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.attraction_hours_soft_pin_resolver.AttractionOperatingHoursResolver.fetch_configured_operating_hours_seconds',
      lambda conn, attraction, *, visit_date, zoo_operating_hours: None )

   result = AttractionHoursSoftPinResolver.resolve(
      object(),
      attractions=[ splash ],
      loop_units=[ _loop_unit( 'splash', [ splash ] ) ],
      visit_date=DATE_2026_06_20,
      zoo_operating_hours=OperatingHours(
         open_seconds=DateValues.time_value_in_seconds( TIME_9_00_AM ),
         close_seconds=DateValues.time_value_in_seconds( TIME_7_00_PM ) ) )

   assert result == []


def Test_Resolve_TestAttractionWithoutViewingSpotIndex_ExpectEmpty(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   splash = ItineraryAttractionRecord(
      attraction=SPLASH_ISLAND,
      old_likelihood=None,
      new_likelihood=100 )

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.attraction_hours_soft_pin_resolver.AttractionOperatingHoursResolver.fetch_configured_operating_hours_seconds',
      lambda conn, attraction, *, visit_date, zoo_operating_hours: OperatingHours(
         open_seconds=DateValues.time_value_in_seconds( TIME_12_00_PM ),
         close_seconds=DateValues.time_value_in_seconds( TIME_5_00_PM ) ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.attraction_hours_soft_pin_resolver.LoopPinSegmentSplitter.viewing_spot_index_for_stop',
      lambda loop_id, stop: None )

   result = AttractionHoursSoftPinResolver.resolve(
      object(),
      attractions=[ splash ],
      loop_units=[ _loop_unit( 'splash', [ splash ] ) ],
      visit_date=DATE_2026_06_20,
      zoo_operating_hours=OperatingHours(
         open_seconds=DateValues.time_value_in_seconds( TIME_9_00_AM ),
         close_seconds=DateValues.time_value_in_seconds( TIME_7_00_PM ) ) )

   assert result == []
