from __future__ import annotations

from typing import Any

from ...models.animal import Animal
from ...shared.value_conversion import ValueConversion
from .species_exhibit_key_builder import SpeciesExhibitKeyBuilder
from ...walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey


class ViewingSpotKeyBuilder():
   @classmethod
   def name_from_value( cls, value: Any ) -> str | None:
      return ValueConversion.as_nullable_string( value )


   @classmethod
   def from_values(
         cls,
         species: str,
         exhibit: str,
         enclosure_name: Any = None ) -> ViewingSpotNameKey:
      key = SpeciesExhibitKeyBuilder.from_values( species, exhibit )

      return ViewingSpotNameKey(
         key.species,
         key.exhibit,
         cls.name_from_value( enclosure_name ),
      )


   @classmethod
   def from_animal( cls, animal: Animal ) -> ViewingSpotNameKey:
      return cls.from_values(
         animal.species,
         animal.exhibit,
         animal.enclosure_name )
