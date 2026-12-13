from __future__ import annotations

from ...shared.enums.position import Position
from .walk_route_leg import WalkRouteLeg
from .walk_route_point import WalkRoutePoint
from .walk_route_point_slice import WalkRoutePointSlice


class WalkRoutePolylineBuilder():
   @classmethod
   def append_node_id(
         cls,
         route_node_ids: list[ str ],
         node_id: str ) -> None:
      if (
            route_node_ids
            and route_node_ids[ Position.LAST ] == node_id
      ):
         return

      route_node_ids.append( node_id )


   @classmethod
   def append_leg_node_ids(
         cls,
         route_node_ids: list[ str ],
         leg_node_ids: list[ str ] ) -> None:
      for node_id in leg_node_ids:
         cls.append_node_id( route_node_ids, node_id )


   @classmethod
   def inclusive_point_slices_for_legs(
         cls,
         legs: list[ WalkRouteLeg ] ) -> list[ WalkRoutePointSlice ]:
      """Return inclusive (from, to) indices into the route polyline for each leg.

      Continuous legs share a join node stored once in the polyline. After a
      transit ride the next walk leg starts at a different node, so its slice
      begins at the next point instead of reusing the previous end.
      """
      slices: list[ WalkRoutePointSlice ] = []

      for leg_index, leg in enumerate( legs ):
         if not slices:
            from_point_sequence = Position.FIRST
         elif cls._legs_share_join_node( legs[ leg_index + Position.LAST ], leg ):
            from_point_sequence = slices[ Position.LAST ][ Position.SECOND ]
         else:
            from_point_sequence = (
               slices[ Position.LAST ][ Position.SECOND ]
               + Position.SECOND
            )

         to_point_sequence = (
            from_point_sequence + len( leg.node_ids ) + Position.LAST
         )
         slices.append(
            WalkRoutePointSlice( from_point_sequence, to_point_sequence ) )

      return slices


   @classmethod
   def _legs_share_join_node(
         cls,
         previous_leg: WalkRouteLeg,
         current_leg: WalkRouteLeg,
         ) -> bool:
      return (
         previous_leg.node_ids[ Position.LAST ]
         == current_leg.node_ids[ Position.FIRST ]
      )


   @classmethod
   def node_ids_for_point_slice(
         cls,
         points: list[ WalkRoutePoint ],
         *,
         from_point_sequence: int,
         to_point_sequence: int ) -> list[ str ]:
      return [
         point.node_id
         for point in points[
            from_point_sequence:to_point_sequence + Position.SECOND
         ]
      ]
