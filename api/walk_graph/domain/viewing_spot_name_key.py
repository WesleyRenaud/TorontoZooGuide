from __future__ import annotations

from typing import NamedTuple

from ...animals.search.species_exhibit_key import SpeciesExhibitKey
from ...itinerary.schedule_item_key_separator import ScheduleItemKeySeparator
from ...shared.enums.position import Position
from ...shared.value_conversion import ValueConversion


class ViewingSpotNameKey( NamedTuple ):
   species: str
   exhibit: str
   enclosure_name: str | None = None


   @classmethod
   def from_wire( cls, wire: str ) -> ViewingSpotNameKey | None:
      parts = [
         part.strip()
         for part in wire.split( ScheduleItemKeySeparator.VALUE )
      ]

      if len( parts ) not in ( 2, 3 ):
         return None

      species = parts[ Position.FIRST ]
      exhibit = parts[ Position.SECOND ]

      if not species or not exhibit:
         return None

      enclosure_name = (
         ValueConversion.as_nullable_string( parts[ Position.THIRD ] )
         if len( parts ) == 3
         else None )

      return cls(
         species=species,
         exhibit=exhibit,
         enclosure_name=enclosure_name,
      )


   def to_wire( self ) -> str:
      base = (
         f'{ self.species.strip() }'
         f'{ ScheduleItemKeySeparator.VALUE }'
         f'{ self.exhibit.strip() }' )

      if self.enclosure_name:
         return (
            f'{ base }'
            f'{ ScheduleItemKeySeparator.VALUE }'
            f'{ self.enclosure_name.strip() }' )

      return base


   @classmethod
   def wire(
         cls,
         species: str,
         exhibit: str,
         enclosure_name: str | None = None ) -> str:
      return cls(
         species=species,
         exhibit=exhibit,
         enclosure_name=enclosure_name ).to_wire()


   @classmethod
   def parse_species_exhibit( cls, key: str ) -> SpeciesExhibitKey | None:
      parsed = cls.from_wire( key )

      if parsed is None:
         return None

      return SpeciesExhibitKey.from_values( parsed.species, parsed.exhibit )
