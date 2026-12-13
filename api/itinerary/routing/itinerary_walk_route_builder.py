from __future__ import annotations

from .itinerary_walk_route import ItineraryWalkRoute
from .itinerary_walk_route_completion_checker import ItineraryWalkRouteCompletionChecker
from .itinerary_walk_route_stop import ItineraryWalkRouteStop
from ...models import Itinerary
from .return_to_entrance_walk_route_leg_appender import ReturnToEntranceWalkRouteLegAppender
from ...shared.enums import ScheduleItemKind
from ...shared.enums.position import Position
from .transit_station_ride_gap_checker import TransitStationRideGapChecker
from ...walk_graph.data_access.walk_graph_provider import WalkGraphProvider
from ...walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey
from ...walk_graph.domain.walk_graph import WalkGraph
from ...walk_graph.domain.walk_graph_node import WalkGraphNode
from ...walk_graph.representative_walk_node_resolver import RepresentativeWalkNodeResolver
from ...walk_graph.shortest_path_calculator import ShortestPathCalculator
from ...walk_graph.walk_graph_adjacency_builder import WalkGraphAdjacencyBuilder
from .walk_route_anchor import WalkRouteAnchor
from .walk_route_anchor_builder import WalkRouteAnchorBuilder
from .walk_route_leg import WalkRouteLeg
from .walk_route_point import WalkRoutePoint
from .walk_route_polyline_builder import WalkRoutePolylineBuilder
from .walk_travel_time_calculator import WalkTravelTimeCalculator


class ItineraryWalkRouteBuilder():
   @classmethod
   def empty( cls ) -> ItineraryWalkRoute:
      return ItineraryWalkRoute(
         stops=[],
         legs=[],
         points=[] )


   @classmethod
   def build( cls, itinerary: Itinerary ) -> ItineraryWalkRoute:
      ordered_anchors = WalkRouteAnchorBuilder.build( itinerary )

      if not ordered_anchors:
         return cls.empty()

      walk_graph = WalkGraphProvider.fetch()
      adjacency = WalkGraphAdjacencyBuilder.build( walk_graph )
      nodes_by_id = cls._walk_graph_nodes_by_id( walk_graph )
      route_stops: list[ ItineraryWalkRouteStop ] = []
      legs: list[ WalkRouteLeg ] = []
      route_node_ids: list[ str ] = []
      entrance_anchor = ordered_anchors[ Position.FIRST ]
      current_node_id = entrance_anchor.walk_node_ids[ Position.FIRST ]
      entrance_node_id = current_node_id
      previous_anchor = entrance_anchor

      route_stops.append(
         ItineraryWalkRouteStop.from_walk_route_anchor(
            entrance_anchor,
            current_node_id ) )

      for next_anchor in ordered_anchors[ 1: ]:
         next_node_id = cls._resolve_walk_route_anchor_node_id(
            walk_graph,
            from_node_id=current_node_id,
            anchor=next_anchor )

         if next_node_id is None:
            continue

         if TransitStationRideGapChecker.is_gap( previous_anchor, next_anchor ):
            route_stops.append(
               ItineraryWalkRouteStop.from_walk_route_anchor(
                  next_anchor,
                  next_node_id ) )
            current_node_id = next_node_id
            previous_anchor = next_anchor
            continue

         leg_path = ShortestPathCalculator.find(
            walk_graph,
            current_node_id,
            next_node_id,
            adjacency=adjacency )

         if leg_path is None:
            continue

         legs.append(
            WalkTravelTimeCalculator.route_leg_with_travel_time(
               from_item_key=route_stops[ Position.LAST ].item_key,
               to_item_key=next_anchor.item_key,
               from_schedule_item_kind=route_stops[ Position.LAST ].schedule_item_kind,
               to_schedule_item_kind=next_anchor.schedule_item_kind,
               node_ids=leg_path.node_ids,
               length_px=leg_path.length_px ) )
         WalkRoutePolylineBuilder.append_leg_node_ids(
            route_node_ids,
            leg_path.node_ids )
         route_stops.append(
            ItineraryWalkRouteStop.from_walk_route_anchor(
               next_anchor,
               next_node_id ) )
         current_node_id = next_node_id
         previous_anchor = next_anchor

      if not legs:
         return cls.empty()

      if ItineraryWalkRouteCompletionChecker.should_append_return_to_entrance_leg(
            itinerary ):
         ReturnToEntranceWalkRouteLegAppender.append(
            walk_graph,
            entrance_anchor=entrance_anchor,
            entrance_node_id=entrance_node_id,
            current_node_id=current_node_id,
            route_stops=route_stops,
            legs=legs,
            route_node_ids=route_node_ids,
            adjacency=adjacency )

      return ItineraryWalkRoute(
         stops=route_stops,
         legs=legs,
         points=cls._walk_route_points_from_node_ids(
            route_node_ids,
            nodes_by_id ) )


   @classmethod
   def _resolve_walk_route_anchor_node_id(
         cls,
         walk_graph: WalkGraph,
         *,
         from_node_id: str,
         anchor: WalkRouteAnchor ) -> str | None:
      if not anchor.walk_node_ids:
         return None

      if len( anchor.walk_node_ids ) == 1:
         return anchor.walk_node_ids[ Position.FIRST ]

      if anchor.schedule_item_kind == ScheduleItemKind.ANIMAL:
         parsed_key = ViewingSpotNameKey.parse_species_exhibit( anchor.item_key )

         if parsed_key is not None:
            return RepresentativeWalkNodeResolver.resolve(
               walk_graph,
               from_node_id,
               anchor.walk_node_ids )

      return RepresentativeWalkNodeResolver.resolve(
         walk_graph,
         from_node_id,
         anchor.walk_node_ids )


   @classmethod
   def _walk_graph_nodes_by_id(
         cls,
         walk_graph: WalkGraph ) -> dict[ str, WalkGraphNode ]:
      return {
         str( node[ 'id' ] ): node
         for node in walk_graph[ 'nodes' ]
      }


   @classmethod
   def _walk_route_points_from_node_ids(
         cls,
         node_ids: list[ str ],
         nodes_by_id: dict[ str, WalkGraphNode ] ) -> list[ WalkRoutePoint ]:
      points: list[ WalkRoutePoint ] = []

      for node_id in node_ids:
         node = nodes_by_id.get( node_id )

         if node is None:
            continue

         points.append( WalkRoutePoint.from_walk_graph_node( node ) )

      return points
