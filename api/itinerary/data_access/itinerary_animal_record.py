from __future__ import annotations

from dataclasses import dataclass

from ...animals.search.species_exhibit_key import SpeciesExhibitKey
from ...animals.search.species_exhibit_key_builder import SpeciesExhibitKeyBuilder
from ...animals.search.viewing_spot_key_builder import ViewingSpotKeyBuilder
from ...types import Types
from ...walk_graph.domain.animal_master_route_stop_key import AnimalMasterRouteStopKey
from ...walk_graph.domain.master_route_stop_key_builder import MasterRouteStopKeyBuilder
from ...walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey


@dataclass( frozen=True )
class ItineraryAnimalRecord:
   species: str
   exhibit: str
   enclosure_name: str | None = None
   old_likelihood: int | None = None
   new_likelihood: int | None = None
   is_added: bool = False
   covered_by_talk: bool = False
   added_by_transportation: bool = False
   transportation: str | None = None
   start_time: Types.ScheduleTimeKey = None
   end_time: Types.ScheduleTimeKey = None


   def species_exhibit_key( self ) -> SpeciesExhibitKey:
      return SpeciesExhibitKeyBuilder.from_values( self.species, self.exhibit )


   def viewing_spot_key( self ) -> ViewingSpotNameKey:
      species, exhibit, enclosure_name = ViewingSpotKeyBuilder.from_values(
         self.species,
         self.exhibit,
         self.enclosure_name )

      return ViewingSpotNameKey( species, exhibit, enclosure_name )


   def master_route_stop_key( self ) -> AnimalMasterRouteStopKey:
      return MasterRouteStopKeyBuilder.animal(
         self.species,
         self.exhibit,
         self.enclosure_name )
