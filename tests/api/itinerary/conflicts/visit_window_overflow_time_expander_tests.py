from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.conflicts.visit_window_overflow_time_expander import VisitWindowOverflowTimeExpander
from api.itinerary.results.itinerary_save_issue_item import ItinerarySaveIssueItem
from api.itinerary.scheduling.items.schedule_item_travel_time_calculator import ScheduleItemTravelTimeCalculator
from api.shared.calendar_dates import DateValues
from api.shared.enums import ItinerarySaveIssueItemType
from api.shared.enums import ItineraryVisitWindowOverflowEnd

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
SPLASH_ISLAND = TestPlaces.attractions.SPLASH_ISLAND
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_10_30_AM = DateValues.display_time_string( time( 10, 30 ) )
TIME_12_30_PM = DateValues.display_time_string( time( 12, 30 ) )
TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )

ARRIVAL_TIME = DateValues.display_time_string( time( 11, 0 ) )
DEPARTURE_TIME = DateValues.display_time_string( time( 13, 0 ) )
TRAVEL_SECONDS = 600


@pytest.fixture
def stub_overflow_travel( monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      ScheduleItemTravelTimeCalculator,
      'walk_node_id_for_attraction',
      lambda name: 'n-attraction' )
   monkeypatch.setattr(
      ScheduleItemTravelTimeCalculator,
      'walk_node_id_for_guardians_talk',
      lambda name, location='', enclosure_name=None: 'n-talk' )
   monkeypatch.setattr(
      ScheduleItemTravelTimeCalculator,
      'walk_node_id_for_wild_encounter',
      lambda meeting_spot: 'n-encounter' )
   monkeypatch.setattr(
      ScheduleItemTravelTimeCalculator,
      'entrance_travel_seconds_to_walk_node',
      lambda walk_node_id: TRAVEL_SECONDS )
   monkeypatch.setattr(
      ScheduleItemTravelTimeCalculator,
      'entrance_travel_seconds_from_walk_node',
      lambda walk_node_id: TRAVEL_SECONDS )


def _issue_item(
      *,
      name: str,
      start_time: str,
      end_time: str,
      overflow_end: ItineraryVisitWindowOverflowEnd,
      item_type: str = ItinerarySaveIssueItemType.ATTRACTION ) -> ItinerarySaveIssueItem:
   return ItinerarySaveIssueItem(
      name=name,
      start_time=start_time,
      end_time=end_time,
      item_type=item_type,
      overflow_end=overflow_end )


def Test_Expand_TestDropAll_ExpectUnchangedTimes(
      stub_overflow_travel: None ) -> None:
   arrival_time, departure_time = VisitWindowOverflowTimeExpander.expand(
      ARRIVAL_TIME,
      DEPARTURE_TIME,
      [] )

   assert arrival_time == ARRIVAL_TIME
   assert departure_time == DEPARTURE_TIME


def Test_Expand_TestKeepArrivalOnly_ExpectArrivalMoved(
      stub_overflow_travel: None ) -> None:
   kept_item = _issue_item(
      name=SPLASH_ISLAND,
      start_time=TIME_10_00_AM,
      end_time=TIME_10_30_AM,
      overflow_end=ItineraryVisitWindowOverflowEnd.ARRIVAL )

   arrival_time, departure_time = VisitWindowOverflowTimeExpander.expand(
      ARRIVAL_TIME,
      DEPARTURE_TIME,
      [ kept_item ] )

   assert arrival_time == DateValues.schedule_time_key_from_seconds(
      ( DateValues.time_value_in_seconds( kept_item.start_time ) or 0 )
      - TRAVEL_SECONDS )
   assert departure_time == DEPARTURE_TIME


def Test_Expand_TestKeepDepartureOnly_ExpectDepartureMoved(
      stub_overflow_travel: None ) -> None:
   kept_item = _issue_item(
      name=SPLASH_ISLAND,
      start_time=TIME_12_30_PM,
      end_time=TIME_2_00_PM,
      overflow_end=ItineraryVisitWindowOverflowEnd.DEPARTURE )

   arrival_time, departure_time = VisitWindowOverflowTimeExpander.expand(
      ARRIVAL_TIME,
      DEPARTURE_TIME,
      [ kept_item ] )

   assert arrival_time == ARRIVAL_TIME
   assert departure_time == DateValues.schedule_time_key_from_seconds(
      ( DateValues.time_value_in_seconds( kept_item.end_time ) or 0 )
      + TRAVEL_SECONDS )


def Test_Expand_TestKeepBothEnds_ExpectBothMoved(
      stub_overflow_travel: None ) -> None:
   kept_item = _issue_item(
      name=AFRICAN_LION,
      start_time=TIME_10_00_AM,
      end_time=TIME_2_00_PM,
      overflow_end=ItineraryVisitWindowOverflowEnd.BOTH,
      item_type=ItinerarySaveIssueItemType.GUARDIANS_TALK )

   arrival_time, departure_time = VisitWindowOverflowTimeExpander.expand(
      ARRIVAL_TIME,
      DEPARTURE_TIME,
      [ kept_item ] )

   assert arrival_time == DateValues.schedule_time_key_from_seconds(
      ( DateValues.time_value_in_seconds( kept_item.start_time ) or 0 )
      - TRAVEL_SECONDS )
   assert departure_time == DateValues.schedule_time_key_from_seconds(
      ( DateValues.time_value_in_seconds( kept_item.end_time ) or 0 )
      + TRAVEL_SECONDS )


def Test_Expand_TestKeepOneOfTwoPinching_ExpectOnlyThatEndMoved(
      stub_overflow_travel: None ) -> None:
   arrival_item = _issue_item(
      name='Morning Ride',
      start_time=TIME_10_00_AM,
      end_time=DateValues.display_time_string( time( 10, 20 ) ),
      overflow_end=ItineraryVisitWindowOverflowEnd.ARRIVAL )

   arrival_time, departure_time = VisitWindowOverflowTimeExpander.expand(
      ARRIVAL_TIME,
      DEPARTURE_TIME,
      [ arrival_item ] )

   assert arrival_time == DateValues.schedule_time_key_from_seconds(
      ( DateValues.time_value_in_seconds( arrival_item.start_time ) or 0 )
      - TRAVEL_SECONDS )
   assert departure_time == DEPARTURE_TIME


def Test_Expand_TestKeepEncounter_ExpectDepartureMoved(
      stub_overflow_travel: None ) -> None:
   kept_item = _issue_item(
      name=TestPlaces.exhibits.AFRICAN_RAINFOREST,
      start_time=TIME_12_30_PM,
      end_time=TIME_2_00_PM,
      overflow_end=ItineraryVisitWindowOverflowEnd.DEPARTURE,
      item_type=ItinerarySaveIssueItemType.WILD_ENCOUNTER )

   arrival_time, departure_time = VisitWindowOverflowTimeExpander.expand(
      ARRIVAL_TIME,
      DEPARTURE_TIME,
      [ kept_item ] )

   assert arrival_time == ARRIVAL_TIME
   assert departure_time == DateValues.schedule_time_key_from_seconds(
      ( DateValues.time_value_in_seconds( kept_item.end_time ) or 0 )
      + TRAVEL_SECONDS )


def Test_Expand_TestUnknownItemType_ExpectWalkNodeNone(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   walked_nodes: list[ str | None ] = []
   kept_item = _issue_item(
      name=AFRICAN_LION,
      start_time=TIME_10_00_AM,
      end_time=TIME_10_30_AM,
      overflow_end=ItineraryVisitWindowOverflowEnd.ARRIVAL,
      item_type=ItinerarySaveIssueItemType.ANIMAL )
   monkeypatch.setattr(
      ScheduleItemTravelTimeCalculator,
      'entrance_travel_seconds_to_walk_node',
      lambda walk_node_id: walked_nodes.append( walk_node_id ) or 0 )

   arrival_time, departure_time = VisitWindowOverflowTimeExpander.expand(
      ARRIVAL_TIME,
      DEPARTURE_TIME,
      [ kept_item ] )

   assert walked_nodes == [ None ]
   assert arrival_time == kept_item.start_time
   assert departure_time == DEPARTURE_TIME
