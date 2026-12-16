from __future__ import annotations

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.routing.itinerary_stop import ENTRANCE_ITEM_KEY
from api.itinerary.routing.itinerary_walk_route_stop import ItineraryWalkRouteStop
from api.itinerary.routing.return_to_entrance_walk_route_leg_appender import ReturnToEntranceWalkRouteLegAppender
from api.itinerary.routing.walk_route_anchor import WalkRouteAnchor
from api.itinerary.routing.walk_route_leg import WalkRouteLeg
from api.shared.enums import Position, ScheduleItemKind
from api.walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey
from api.walk_graph.domain.walk_graph import WalkGraph
from api.walk_graph.domain.walk_graph_node import WalkGraphNode
from api.walk_graph.shortest_path_calculator import ShortestPathCalculator


def _node( node_id: str, x_px: float, y_px: float ) -> WalkGraphNode:
   return {
      'id': node_id,
      'x': x_px / 100.0,
      'y': y_px / 100.0,
      'x_px': x_px,
      'y_px': y_px,
   }


ENTRANCE_NODE_ID = 'n-1'
DESTINATION_NODE_ID = 'n-2'

TEST_GRAPH: WalkGraph = {
   'map_width_px': 100,
   'map_height_px': 100,
   'entrance_node_id': ENTRANCE_NODE_ID,
   'nodes': [
      _node( ENTRANCE_NODE_ID, 0.0, 0.0 ),
      _node( DESTINATION_NODE_ID, 10.0, 0.0 ),
   ],
   'edges': [
      { 'from': ENTRANCE_NODE_ID, 'to': DESTINATION_NODE_ID, 'length_px': 10.0 },
      { 'from': DESTINATION_NODE_ID, 'to': ENTRANCE_NODE_ID, 'length_px': 10.0 },
   ],
}

ENTRANCE_ANCHOR = WalkRouteAnchor(
   schedule_item_kind=ScheduleItemKind.ENTRANCE,
   item_key=ENTRANCE_ITEM_KEY,
   walk_node_ids=[ ENTRANCE_NODE_ID ] )

LION_ITEM_KEY = ViewingSpotNameKey.wire(
   species='Lion',
   exhibit=TestPlaces.exhibits.AFRICA_SAVANNA )


def Test_Append_TestAlreadyAtEntrance_ExpectNoLegAppended() -> None:
   entrance_stop = ItineraryWalkRouteStop.from_walk_route_anchor(
      ENTRANCE_ANCHOR,
      ENTRANCE_NODE_ID )
   route_stops = [ entrance_stop ]
   legs: list[ WalkRouteLeg ] = []
   route_node_ids: list[ str ] = []

   ReturnToEntranceWalkRouteLegAppender.append(
      TEST_GRAPH,
      entrance_anchor=ENTRANCE_ANCHOR,
      entrance_node_id=ENTRANCE_NODE_ID,
      current_node_id=ENTRANCE_NODE_ID,
      route_stops=route_stops,
      legs=legs,
      route_node_ids=route_node_ids )

   assert legs == []
   assert route_stops == [ entrance_stop ]
   assert route_node_ids == []


def Test_Append_TestAwayFromEntrance_ExpectShortestPathLegAppended() -> None:
   from_stop = ItineraryWalkRouteStop(
      schedule_item_kind=ScheduleItemKind.ANIMAL,
      item_key=LION_ITEM_KEY,
      walk_node_id=DESTINATION_NODE_ID )
   route_stops = [ from_stop ]
   legs: list[ WalkRouteLeg ] = []
   route_node_ids: list[ str ] = []
   expected_node_ids = ShortestPathCalculator.node_ids(
      TEST_GRAPH,
      DESTINATION_NODE_ID,
      ENTRANCE_NODE_ID )

   ReturnToEntranceWalkRouteLegAppender.append(
      TEST_GRAPH,
      entrance_anchor=ENTRANCE_ANCHOR,
      entrance_node_id=ENTRANCE_NODE_ID,
      current_node_id=DESTINATION_NODE_ID,
      route_stops=route_stops,
      legs=legs,
      route_node_ids=route_node_ids )

   assert expected_node_ids is not None
   assert len( legs ) == 1
   assert legs[ Position.FIRST ].to_item_key == ENTRANCE_ANCHOR.item_key
   assert legs[ Position.FIRST ].node_ids == expected_node_ids
   assert route_stops[ Position.LAST ].item_key == ENTRANCE_ANCHOR.item_key
   assert route_stops[ Position.LAST ].walk_node_id == ENTRANCE_NODE_ID
   assert route_node_ids == list( expected_node_ids )


def Test_Append_TestNoReturnPath_ExpectNoLegAppended(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   from_stop = ItineraryWalkRouteStop(
      schedule_item_kind=ScheduleItemKind.ANIMAL,
      item_key=LION_ITEM_KEY,
      walk_node_id=DESTINATION_NODE_ID )
   route_stops = [ from_stop ]
   legs: list[ WalkRouteLeg ] = []
   route_node_ids: list[ str ] = []
   monkeypatch.setattr(
      ShortestPathCalculator,
      'find',
      lambda *args, **kwargs: None )

   ReturnToEntranceWalkRouteLegAppender.append(
      TEST_GRAPH,
      entrance_anchor=ENTRANCE_ANCHOR,
      entrance_node_id=ENTRANCE_NODE_ID,
      current_node_id=DESTINATION_NODE_ID,
      route_stops=route_stops,
      legs=legs,
      route_node_ids=route_node_ids )

   assert legs == []
   assert route_stops == [ from_stop ]
   assert route_node_ids == []
