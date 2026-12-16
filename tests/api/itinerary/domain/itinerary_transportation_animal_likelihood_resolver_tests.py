from __future__ import annotations

from datetime import date
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.domain.itinerary_transportation_animal_likelihood_resolver import ItineraryTransportationAnimalLikelihoodResolver
from api.models.animal import Animal
from api.shared.date_values import DateValues
from api.transportation.data_access.transportation_animal_record import TransportationAnimalRecord


GIRAFFE_LINK = TransportationAnimalRecord(
   transportation=TestPlaces.transportation.ZOOMMOBILE,
   from_station=TestPlaces.transportation.CANADIAN_DOMAIN_ZOOMOBILE_STATION,
   to_station=TestPlaces.transportation.AFRICA_ZOOMOBILE_STATION,
   species=TestPlaces.animals.MASAI_GIRAFFE,
   exhibit=TestPlaces.exhibits.AFRICA_SAVANNA,
   enclosure_name=TestPlaces.enclosures.OUTDOOR,
)


@pytest.fixture
def resolver_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.execute(
      """   CREATE TABLE ItineraryDate (
               ITINERARY_DATE       TEXT,
               ARRIVAL_TIME         TEXT,
               DEPARTURE_TIME       TEXT
            );
      """ )
   conn.execute(
      f"""   INSERT INTO ItineraryDate ( ITINERARY_DATE )
            VALUES ( '{ DateValues.date_key_string( date( 2026, 6, 15 ) ) }' );
      """ )
   conn.commit()
   yield conn
   conn.close()


def Test_Resolve_TestVisitDateAndViewableAnimal_ExpectLikelihood(
      resolver_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   likelihood = 80
   animal = Animal(
      species=GIRAFFE_LINK.species,
      exhibit=GIRAFFE_LINK.exhibit,
      enclosure_name=GIRAFFE_LINK.enclosure_name,
      likelihood=likelihood )

   def get_animals_for_saved_itinerary(
         *,
         day: int,
         month: int,
         year: int,
         saved_animals: list,
         temp: float | None = None ) -> list[ Animal ]:
      return [ animal ]

   monkeypatch.setattr(
      'api.itinerary.domain.itinerary_transportation_animal_likelihood_resolver.'
      'AnimalCoordinator.get_animals_for_saved_itinerary',
      get_animals_for_saved_itinerary )

   likelihoods = ItineraryTransportationAnimalLikelihoodResolver.resolve(
      resolver_conn,
      [ GIRAFFE_LINK ] )

   assert likelihoods.for_link( GIRAFFE_LINK ) == animal.likelihood
