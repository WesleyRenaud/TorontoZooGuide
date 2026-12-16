from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.routing.itinerary_stop import ENTRANCE_ITEM_KEY
from api.itinerary.routing.itinerary_stop import ItineraryStop
from api.itinerary.routing.itinerary_stop_walk_route_sorter import ItineraryStopWalkRouteSorter
from api.shared.date_values import DateValues
from api.shared.enums import ScheduleItemKind
from api.walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA

ENTRANCE_STOP = ItineraryStop(
   schedule_item_kind=ScheduleItemKind.ENTRANCE,
   item_key=ENTRANCE_ITEM_KEY,
   walk_node_ids=[ 'n-1' ],
)

UNSCHEDULED_LION_STOP = ItineraryStop(
   schedule_item_kind=ScheduleItemKind.ANIMAL,
   item_key=ViewingSpotNameKey.wire(
      species=AFRICAN_LION,
      exhibit=AFRICA_SAVANNA ),
   walk_node_ids=[ 'n-2' ],
)

SCHEDULED_LION_STOP = ItineraryStop(
   schedule_item_kind=ScheduleItemKind.ANIMAL,
   item_key=ViewingSpotNameKey.wire(
      species=AFRICAN_LION,
      exhibit=AFRICA_SAVANNA ),
   walk_node_ids=[ 'n-2' ],
   is_fixed_time=True,
   start_time=DateValues.display_time_string( time( 14, 0 ) ),
   end_time=DateValues.display_time_string( time( 14, 30 ) ),
)

SCHEDULED_ENCOUNTER_STOP = ItineraryStop(
   schedule_item_kind=ScheduleItemKind.WILD_ENCOUNTER,
   item_key='Guardians of White Rhinos',
   walk_node_ids=[ 'n-3' ],
   meeting_spot='Wild Encounter - Penguin Meeting Spot',
   is_fixed_time=True,
   start_time=DateValues.display_time_string( time( 11, 0 ) ),
   end_time=DateValues.display_time_string( time( 11, 45 ) ),
)


def Test_Sort_TestUnscheduledStopsOnly_ExpectEmptyList() -> None:
   stops = [ ENTRANCE_STOP, UNSCHEDULED_LION_STOP ]

   ordered_stops = ItineraryStopWalkRouteSorter.sort( stops )

   assert ordered_stops == []


def Test_Sort_TestScheduledStops_ExpectEntranceFirstThenStartTimeOrder() -> None:
   stops = [ ENTRANCE_STOP, SCHEDULED_LION_STOP, SCHEDULED_ENCOUNTER_STOP ]

   ordered_stops = ItineraryStopWalkRouteSorter.sort( stops )

   assert [ stop.item_key for stop in ordered_stops ] == [
      ENTRANCE_STOP.item_key,
      SCHEDULED_ENCOUNTER_STOP.item_key,
      SCHEDULED_LION_STOP.item_key,
   ]


def Test_Sort_TestScheduledStopsWithoutEntrance_ExpectScheduledOnly() -> None:
   stops = [ SCHEDULED_ENCOUNTER_STOP, SCHEDULED_LION_STOP ]

   ordered_stops = ItineraryStopWalkRouteSorter.sort( stops )

   assert [ stop.item_key for stop in ordered_stops ] == [
      SCHEDULED_ENCOUNTER_STOP.item_key,
      SCHEDULED_LION_STOP.item_key,
   ]
