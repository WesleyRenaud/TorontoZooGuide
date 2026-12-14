from __future__ import annotations

from datetime import time

import pytest

from api.itinerary.domain.itinerary_transportation_animal_visibility_filter import ItineraryTransportationAnimalVisibilityFilter
from api.models.animal import Animal
from api.models.itinerary_transportation_leg import ItineraryTransportationLeg
from api.shared.date_values import DateValues
from api.transportation.data_access.transportation_animal_provider import TransportationAnimalProvider
from api.transportation.data_access.transportation_animal_record import TransportationAnimalRecord

AFRICAN_LION = 'African Lion'
AFRICA_SAVANNA = 'Africa Savanna'
CANADIAN_DOMAIN_ZOOMOBILE_STATION = 'Canadian Domain Zoomobile Station'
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
      transportation='Zoomobile',
      added_as_attraction=False )


GIRAFFE_LINK = TransportationAnimalRecord(
   transportation='Zoomobile',
   from_station=CANADIAN_DOMAIN_ZOOMOBILE_STATION,
   to_station='Africa Zoomobile Station',
   species='Masai Giraffe',
   exhibit=AFRICA_SAVANNA,
   enclosure_name='Outdoor',
)

ZEBRA_LINK = TransportationAnimalRecord(
   transportation='Zoomobile',
   from_station='Main Zoomobile Station',
   to_station=CANADIAN_DOMAIN_ZOOMOBILE_STATION,
   species="Grevy's Zebra",
   exhibit='Canadian Domain',
   enclosure_name='Savanna Grasslands',
)


def Test_Apply_TestNoTransportationAnimals_ExpectUnchanged() -> None:
   lion = _animal(
      species=AFRICAN_LION,
      exhibit=AFRICA_SAVANNA,
      enclosure_name='Outdoor' )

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
      enclosure_name='Outdoor' )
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
      enclosure_name='Outdoor' )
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
