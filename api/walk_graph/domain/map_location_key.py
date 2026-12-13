from __future__ import annotations

from dataclasses import dataclass

from .map_location_kind import MapLocationKind
from .map_location_sort_key import MapLocationSortKey


@dataclass( frozen=True )
class MapLocationKey:
   kind: MapLocationKind
   name: str
   location: str = ''
   enclosure_name: str = ''


   @staticmethod
   def for_kind(
         kind: MapLocationKind,
         name: str,
         *,
         location: str = '',
         enclosure_name: str | None = '' ) -> MapLocationKey:
      return MapLocationKey(
         kind=kind,
         name=name,
         location=location,
         enclosure_name=enclosure_name or '' )


   def sort_key( self ) -> MapLocationSortKey:
      return MapLocationSortKey(
         self.kind.value,
         self.name.lower(),
         self.location.lower(),
         self.enclosure_name.lower(),
      )
