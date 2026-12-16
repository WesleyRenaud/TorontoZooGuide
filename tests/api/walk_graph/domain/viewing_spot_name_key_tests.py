from __future__ import annotations

from api_test_support.test_places import TestPlaces

from api.animals.search.species_exhibit_key import SpeciesExhibitKey
from api.itinerary.schedule_item_key_separator import ScheduleItemKeySeparator
from api.walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICAN_PENGUIN = TestPlaces.animals.AFRICAN_PENGUIN
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA

def Test_FromWire_TestTwoPartKey_ExpectSpeciesAndExhibit() -> None:
   species = AFRICAN_LION
   exhibit = AFRICA_SAVANNA
   wire = ViewingSpotNameKey.wire( species=species, exhibit=exhibit )

   key = ViewingSpotNameKey.from_wire( wire )

   assert key == ViewingSpotNameKey( species=species, exhibit=exhibit )


def Test_FromWire_TestThreePartKey_ExpectEnclosureName() -> None:
   species = AFRICAN_PENGUIN
   exhibit = AFRICA_SAVANNA
   enclosure_name = TestPlaces.enclosures.OUTDOOR
   wire = ViewingSpotNameKey.wire(
      species=species,
      exhibit=exhibit,
      enclosure_name=enclosure_name )

   key = ViewingSpotNameKey.from_wire( wire )

   assert key == ViewingSpotNameKey(
      species=species,
      exhibit=exhibit,
      enclosure_name=enclosure_name )


def Test_FromWire_TestMissingSeparator_ExpectNone() -> None:
   wire = AFRICAN_LION

   key = ViewingSpotNameKey.from_wire( wire )

   assert key is None


def Test_FromWire_TestEmptySpecies_ExpectNone() -> None:
   exhibit = AFRICA_SAVANNA
   wire = f'{ ScheduleItemKeySeparator.VALUE }{ exhibit }'

   key = ViewingSpotNameKey.from_wire( wire )

   assert key is None


def Test_FromWire_TestEmptyExhibit_ExpectNone() -> None:
   species = AFRICAN_LION
   wire = f'{ species }{ ScheduleItemKeySeparator.VALUE }'

   key = ViewingSpotNameKey.from_wire( wire )

   assert key is None


def Test_ToWire_TestWithEnclosure_ExpectThreePartWire() -> None:
   species = AFRICAN_PENGUIN
   exhibit = AFRICA_SAVANNA
   enclosure_name = TestPlaces.enclosures.OUTDOOR
   key = ViewingSpotNameKey(
      species=species,
      exhibit=exhibit,
      enclosure_name=enclosure_name )

   wire = key.to_wire()

   assert wire == ViewingSpotNameKey.wire(
      species=key.species,
      exhibit=key.exhibit,
      enclosure_name=key.enclosure_name )


def Test_Wire_TestSpeciesAndExhibit_ExpectWireString() -> None:
   species = AFRICAN_LION
   exhibit = AFRICA_SAVANNA

   wire = ViewingSpotNameKey.wire( species=species, exhibit=exhibit )

   assert wire == (
      f'{ species }'
      f'{ ScheduleItemKeySeparator.VALUE }'
      f'{ exhibit }' )


def Test_ParseSpeciesExhibit_TestValidKey_ExpectSpeciesAndExhibit() -> None:
   species = AFRICAN_LION
   exhibit = AFRICA_SAVANNA
   wire = ViewingSpotNameKey.wire( species=species, exhibit=exhibit )

   parsed = ViewingSpotNameKey.parse_species_exhibit( wire )

   assert parsed == SpeciesExhibitKey.from_values( species, exhibit )


def Test_ParseSpeciesExhibit_TestInvalidKey_ExpectNone() -> None:
   wire = 'invalid'

   parsed = ViewingSpotNameKey.parse_species_exhibit( wire )

   assert parsed is None
