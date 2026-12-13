from __future__ import annotations

from typing import NamedTuple

from .animal_listing import AnimalListing
from api.animals.search.species_exhibit_key import SpeciesExhibitKey


class AnimalCatalogueListings( NamedTuple ):
   app: dict[ SpeciesExhibitKey, AnimalListing ]
   website: dict[ SpeciesExhibitKey, AnimalListing ]
