from __future__ import annotations

from typing import NamedTuple

from api.animals.domain.animal_species_exhibit import AnimalSpeciesExhibit
from api.animals.domain.temporary_off_display_animal import TemporaryOffDisplayAnimal
from api.animals.status.animal_viewing_alert import AnimalViewingAlert
from api.models import Update
from api.walk_graph.domain.viewing_spot_reference import ViewingSpotReference


class ClosureViewingAlertLoad( NamedTuple ):
   closures: list[ Update ]
   placements: list[ AnimalSpeciesExhibit ]
   off_display: list[ TemporaryOffDisplayAnimal ]
   alerts: list[ AnimalViewingAlert ]
   enclosures: list[ ViewingSpotReference ]
