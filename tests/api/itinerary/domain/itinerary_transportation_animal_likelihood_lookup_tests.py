from __future__ import annotations

from api_test_support.test_places import TestPlaces

from api.itinerary.domain.itinerary_transportation_animal_likelihood_lookup import ItineraryTransportationAnimalLikelihoodLookup
from api.models.animal import Animal
from api.transportation.data_access.transportation_animal_record import TransportationAnimalRecord


GIRAFFE_LINK = TransportationAnimalRecord(
   transportation=TestPlaces.transportation.ZOOMMOBILE,
   from_station=TestPlaces.transportation.CANADIAN_DOMAIN_ZOOMOBILE_STATION,
   to_station=TestPlaces.transportation.AFRICA_ZOOMOBILE_STATION,
   species=TestPlaces.animals.MASAI_GIRAFFE,
   exhibit=TestPlaces.exhibits.AFRICA_SAVANNA,
   enclosure_name=TestPlaces.enclosures.OUTDOOR,
)


def Test_ForLink_TestMatchingAnimal_ExpectLikelihood() -> None:
   likelihood = 80
   animal = Animal(
      species=GIRAFFE_LINK.species,
      exhibit=GIRAFFE_LINK.exhibit,
      enclosure_name=GIRAFFE_LINK.enclosure_name,
      likelihood=likelihood )
   lookup = ItineraryTransportationAnimalLikelihoodLookup( [ animal ] )

   resolved = lookup.for_link( GIRAFFE_LINK )

   assert resolved == animal.likelihood


def Test_ForLink_TestMissingSpot_ExpectZero() -> None:
   lookup = ItineraryTransportationAnimalLikelihoodLookup( [] )

   resolved = lookup.for_link( GIRAFFE_LINK )

   assert resolved == 0
