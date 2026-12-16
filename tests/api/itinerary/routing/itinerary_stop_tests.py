from __future__ import annotations

from api_test_support.test_places import TestPlaces

from api.itinerary.routing.itinerary_stop import ItineraryStop
from api.shared.enums import ScheduleItemKind
from api.walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey


def Test_PrimaryWalkNodeId_TestEmptyWalkNodes_ExpectNone() -> None:
   species = TestPlaces.animals.AFRICAN_LION
   exhibit = TestPlaces.exhibits.AFRICA_SAVANNA
   stop = ItineraryStop(
      walk_node_ids=[],
      schedule_item_kind=ScheduleItemKind.ANIMAL,
      item_key=ViewingSpotNameKey.wire( species=species, exhibit=exhibit ) )

   walk_node_id = stop.primary_walk_node_id()

   assert walk_node_id is None
