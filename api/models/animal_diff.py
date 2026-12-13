from __future__ import annotations

from ..animals.search.species_exhibit_key import SpeciesExhibitKey
from ..shared.value_conversion import ValueConversion
from ..types import Types
from ..walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey


class AnimalDiff:
   species: str
   exhibit: str
   enclosure_name: str | None
   old_likelihood: int | None
   new_likelihood: int | None
   is_added: bool
   covered_by_talk: bool
   added_by_transportation: bool
   start_time: Types.ScheduleTimeKey
   end_time: Types.ScheduleTimeKey


   def __init__(
         self,
         species: str,
         exhibit: str,
         old_likelihood: int | None,
         new_likelihood: int | None,
         enclosure_name: str | None = None,
         is_added: bool = False,
         covered_by_talk: bool = False,
         added_by_transportation: bool = False,
         start_time: Types.ScheduleTimeKey = None,
         end_time: Types.ScheduleTimeKey = None ) -> None:
      self.species = species
      self.exhibit = exhibit
      self.enclosure_name = enclosure_name
      self.old_likelihood = old_likelihood
      self.new_likelihood = new_likelihood
      self.is_added = is_added
      self.covered_by_talk = covered_by_talk
      self.added_by_transportation = added_by_transportation
      self.start_time = start_time
      self.end_time = end_time


   def viewing_spot_key( self ) -> ViewingSpotNameKey:
      key = SpeciesExhibitKey.from_values( self.species, self.exhibit )

      return ViewingSpotNameKey(
         key.species,
         key.exhibit,
         ValueConversion.as_nullable_string( self.enclosure_name ),
      )


   def to_dict( self ) -> dict[ str, object ]:
      return {
         'species': self.species,
         'exhibit': self.exhibit,
         'enclosure_name': self.enclosure_name,
         'old_likelihood': self.old_likelihood,
         'new_likelihood': self.new_likelihood,
         'is_added': self.is_added,
         'covered_by_talk': self.covered_by_talk,
         'added_by_transportation': self.added_by_transportation,
         'start_time': self.start_time,
         'end_time': self.end_time,
      }
