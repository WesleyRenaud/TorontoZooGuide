from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.domain.itinerary_transportation_animal_visibility_filter import ItineraryTransportationAnimalVisibilityFilter
from api.models.animal import Animal
from api.models.itinerary_transportation_leg import ItineraryTransportationLeg
from api.shared.date_values import DateValues
from api.transportation.data_access.transportation_animal_provider import TransportationAnimalProvider
from api.transportation.data_access.transportation_animal_record import TransportationAnimalRecord

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
CANADIAN_DOMAIN_ZOOMOBILE_STATION = TestPlaces.transportation.CANADIAN_DOMAIN_ZOOMOBILE_STATION
TIME_10_20_AM = DateValues.display_time_string( time( 10, 20 ) )
TIME_10_30_AM = DateValues.display_time_string( time( 10, 30 ) )

def _animal(
      *,
      species: str,
      exhibit: str,
      enclosure_name: str,
      added_by_transportation: bool = False ) -> Animal:
   return Animal(
      species=species,
      exhibit=exhibit,
      enclosure_name=enclosure_name,
      added_by_transportation=added_by_transportation )


def _leg(
      *,
      from_station: str,
      to_station: str,
      start_time: str,
      end_time: str ) -> ItineraryTransportationLeg:
   return ItineraryTransportationLeg(
      from_station=from_station,
      to_station=to_station,
      start_time=start_time,
      end_time=end_time,
      transportation=TestPlaces.transportation.ZOOMMOBILE,
      added_as_attraction=False )


GIRAFFE_LINK = TransportationAnimalRecord(
   transportation=TestPlaces.transportation.ZOOMMOBILE,
   from_station=CANADIAN_DOMAIN_ZOOMOBILE_STATION,
   to_station=TestPlaces.transportation.AFRICA_ZOOMOBILE_STATION,
   species=TestPlaces.animals.MASAI_GIRAFFE,
   exhibit=AFRICA_SAVANNA,
   enclosure_name=TestPlaces.enclosures.OUTDOOR,
)

ZEBRA_LINK = TransportationAnimalRecord(
   transportation=TestPlaces.transportation.ZOOMMOBILE,
   from_station=TestPlaces.transportation.MAIN_ZOOMOBILE_STATION,
   to_station=CANADIAN_DOMAIN_ZOOMOBILE_STATION,
   species=TestPlaces.animals.GREVYS_ZEBRA,
   exhibit=TestPlaces.exhibits.CANADIAN_DOMAIN,
   enclosure_name='Savanna Grasslands',
)


def Test_Apply_TestNoTransportationAnimals_ExpectUnchanged() -> None:
   lion = _animal(
      species=AFRICAN_LION,
      exhibit=AFRICA_SAVANNA,
      enclosure_name=TestPlaces.enclosures.OUTDOOR )

   animals = ItineraryTransportationAnimalVisibilityFilter.apply(
      [ lion ],
      itinerary_legs=[] )

   assert animals == [ lion ]


def Test_Apply_TestMatchingHop_ExpectTransportationAnimalKept(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   giraffe = _animal(
      species=GIRAFFE_LINK.species,
      exhibit=GIRAFFE_LINK.exhibit,
      enclosure_name=GIRAFFE_LINK.enclosure_name,
      added_by_transportation=True )
   lion = _animal(
      species=AFRICAN_LION,
      exhibit=AFRICA_SAVANNA,
      enclosure_name=TestPlaces.enclosures.OUTDOOR )
   matching_leg = _leg(
      from_station=GIRAFFE_LINK.from_station,
      to_station=GIRAFFE_LINK.to_station,
      start_time=TIME_10_20_AM,
      end_time=TIME_10_30_AM )
   monkeypatch.setattr(
      TransportationAnimalProvider,
      'fetch_all',
      lambda conn: [ GIRAFFE_LINK ] )

   animals = ItineraryTransportationAnimalVisibilityFilter.apply(
      [ giraffe, lion ],
      itinerary_legs=[ matching_leg ] )

   assert animals == [ giraffe, lion ]


def Test_Apply_TestMissingHop_ExpectTransportationAnimalHidden(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   giraffe = _animal(
      species=GIRAFFE_LINK.species,
      exhibit=GIRAFFE_LINK.exhibit,
      enclosure_name=GIRAFFE_LINK.enclosure_name,
      added_by_transportation=True )
   lion = _animal(
      species=AFRICAN_LION,
      exhibit=AFRICA_SAVANNA,
      enclosure_name=TestPlaces.enclosures.OUTDOOR )
   monkeypatch.setattr(
      TransportationAnimalProvider,
      'fetch_all',
      lambda conn: [ GIRAFFE_LINK ] )

   animals = ItineraryTransportationAnimalVisibilityFilter.apply(
      [ giraffe, lion ],
      itinerary_legs=[] )

   assert animals == [ lion ]


def Test_Apply_TestUnknownCatalogSpot_ExpectTransportationAnimalHidden(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   giraffe = _animal(
      species=GIRAFFE_LINK.species,
      exhibit=GIRAFFE_LINK.exhibit,
      enclosure_name=GIRAFFE_LINK.enclosure_name,
      added_by_transportation=True )
   unmatched_leg = _leg(
      from_station=GIRAFFE_LINK.from_station,
      to_station=GIRAFFE_LINK.to_station,
      start_time=TIME_10_20_AM,
      end_time=TIME_10_30_AM )
   monkeypatch.setattr(
      TransportationAnimalProvider,
      'fetch_all',
      lambda conn: [ ZEBRA_LINK ] )

   animals = ItineraryTransportationAnimalVisibilityFilter.apply(
      [ giraffe ],
      itinerary_legs=[ unmatched_leg ] )

   assert animals == []
