from __future__ import annotations

from ...models import Animal
from ...shared.name_matching_query_builder import NameMatchingQueryBuilder
from .viewing_spot_key_builder import ViewingSpotKeyBuilder
from ...walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey


class AnimalsMatchingQueryBuilder():
   @classmethod
   def sort_by_species_and_exhibit(
         cls,
         animals: list[ Animal ] ) -> list[ Animal ]:
      def sort_key( animal: Animal ) -> ViewingSpotNameKey:
         species, exhibit, enclosure_name = ViewingSpotKeyBuilder.from_animal( animal )
         return ViewingSpotNameKey( species, exhibit, enclosure_name or '' )

      sorted_animals = list( animals )
      sorted_animals.sort( key=sort_key )
      return sorted_animals


   @classmethod
   def build(
         cls,
         animals: list[ Animal ],
         query: str ) -> list[ Animal ]:
      filtered = NameMatchingQueryBuilder.build(
         animals,
         query,
         Animal.name_key )
      return cls.sort_by_species_and_exhibit( filtered )
