from __future__ import annotations

from api_test_support.test_places import TestPlaces

from api.animals.search.species_exhibit_key import SpeciesExhibitKey
from api.animals.search.viewing_spot_key_builder import ViewingSpotKeyBuilder
from api.transportation.data_access.transportation_animal_record import TransportationAnimalRecord

AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
AFRICA_ZOOMOBILE_STATION = TestPlaces.transportation.AFRICA_ZOOMOBILE_STATION
CANADIAN_DOMAIN_ZOOMOBILE_STATION = TestPlaces.transportation.CANADIAN_DOMAIN_ZOOMOBILE_STATION
MASAI_GIRAFFE = TestPlaces.animals.MASAI_GIRAFFE

def Test_ViewingSpotKey_TestGiraffeOutdoor_ExpectNormalizedKey() -> None:
   record = TransportationAnimalRecord(
      transportation=TestPlaces.transportation.ZOOMMOBILE,
      from_station=CANADIAN_DOMAIN_ZOOMOBILE_STATION,
      to_station=AFRICA_ZOOMOBILE_STATION,
      species=MASAI_GIRAFFE,
      exhibit=AFRICA_SAVANNA,
      enclosure_name=TestPlaces.enclosures.OUTDOOR )

   key = record.viewing_spot_key()

   assert key == ViewingSpotKeyBuilder.from_values(
      record.species,
      record.exhibit,
      record.enclosure_name )


def Test_LegKey_TestGiraffeOutdoor_ExpectStations() -> None:
   record = TransportationAnimalRecord(
      transportation=TestPlaces.transportation.ZOOMMOBILE,
      from_station=CANADIAN_DOMAIN_ZOOMOBILE_STATION,
      to_station=AFRICA_ZOOMOBILE_STATION,
      species=MASAI_GIRAFFE,
      exhibit=AFRICA_SAVANNA,
      enclosure_name=TestPlaces.enclosures.OUTDOOR )

   key = record.leg_key()

   assert key == (
      record.transportation,
      record.from_station,
      record.to_station )


def Test_SpeciesExhibitKey_TestGiraffeOutdoor_ExpectNormalizedSpecies() -> None:
   record = TransportationAnimalRecord(
      transportation=TestPlaces.transportation.ZOOMMOBILE,
      from_station=CANADIAN_DOMAIN_ZOOMOBILE_STATION,
      to_station=AFRICA_ZOOMOBILE_STATION,
      species=MASAI_GIRAFFE,
      exhibit=AFRICA_SAVANNA,
      enclosure_name=TestPlaces.enclosures.OUTDOOR )

   key = record.species_exhibit_key()

   assert key == SpeciesExhibitKey.from_values( record.species, record.exhibit )
