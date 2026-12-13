from __future__ import annotations

from dataclasses import dataclass

from .map_location_key import MapLocationKey
from .map_location_kind import MapLocationKind
from .map_location_sort_key import MapLocationSortKey


@dataclass( frozen=True )
class MapLocationWalkNode:
   kind: MapLocationKind
   name: str
   location: str
   x: float
   y: float
   walk_node_id: str
   snap_distance_px: float
   enclosure_name: str = ''


   def location_key( self ) -> MapLocationKey:
      return MapLocationKey(
         kind=self.kind,
         name=self.name,
         location=self.location,
         enclosure_name=self.enclosure_name )


   def sort_key( self ) -> MapLocationSortKey:
      return self.location_key().sort_key()


   @classmethod
   def from_json( cls, row: dict[ str, object ] ) -> MapLocationWalkNode:
      return cls(
         kind=MapLocationKind( str( row[ 'kind' ] ) ),
         name=str( row[ 'name' ] ),
         location=str( row[ 'location' ] ),
         x=float( row[ 'x' ] ),
         y=float( row[ 'y' ] ),
         walk_node_id=str( row[ 'walk_node_id' ] ),
         snap_distance_px=float( row[ 'snap_distance_px' ] ),
         enclosure_name=str( row.get( 'enclosure_name', '' ) ) )
