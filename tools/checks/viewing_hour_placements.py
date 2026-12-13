from __future__ import annotations

from typing import NamedTuple

from api.animals.domain.animal_species_exhibit import AnimalSpeciesExhibit
from api.animals.domain.animal_visibility_schedule import AnimalVisibilitySchedule


class ViewingHourPlacements( NamedTuple ):
   exhibits: list[ AnimalSpeciesExhibit ]
   schedules: list[ AnimalVisibilitySchedule ]
