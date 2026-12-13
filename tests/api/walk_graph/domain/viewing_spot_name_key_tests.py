from __future__ import annotations

from api.animals.search.species_exhibit_key import SpeciesExhibitKey
from api.itinerary.schedule_item_key_separator import ScheduleItemKeySeparator
from api.walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey


def Test_FromWire_TestTwoPartKey_ExpectSpeciesAndExhibit() -> None:
   species = 'African Lion'
   exhibit = 'Africa Savanna'
   wire = ViewingSpotNameKey.wire( species=species, exhibit=exhibit )

   key = ViewingSpotNameKey.from_wire( wire )

   assert key == ViewingSpotNameKey( species=species, exhibit=exhibit )


def Test_FromWire_TestThreePartKey_ExpectEnclosureName() -> None:
   species = 'African Penguin'
   exhibit = 'Africa Savanna'
   enclosure_name = 'Outdoor'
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
   wire = 'African Lion'

   key = ViewingSpotNameKey.from_wire( wire )

   assert key is None


def Test_FromWire_TestEmptySpecies_ExpectNone() -> None:
   exhibit = 'Africa Savanna'
   wire = f'{ ScheduleItemKeySeparator.VALUE }{ exhibit }'

   key = ViewingSpotNameKey.from_wire( wire )

   assert key is None


def Test_FromWire_TestEmptyExhibit_ExpectNone() -> None:
   species = 'African Lion'
   wire = f'{ species }{ ScheduleItemKeySeparator.VALUE }'

   key = ViewingSpotNameKey.from_wire( wire )

   assert key is None


def Test_ToWire_TestWithEnclosure_ExpectThreePartWire() -> None:
   species = 'African Penguin'
   exhibit = 'Africa Savanna'
   enclosure_name = 'Outdoor'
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
   species = 'African Lion'
   exhibit = 'Africa Savanna'

   wire = ViewingSpotNameKey.wire( species=species, exhibit=exhibit )

   assert wire == (
      f'{ species }'
      f'{ ScheduleItemKeySeparator.VALUE }'
      f'{ exhibit }' )


def Test_ParseSpeciesExhibit_TestValidKey_ExpectSpeciesAndExhibit() -> None:
   species = 'African Lion'
   exhibit = 'Africa Savanna'
   wire = ViewingSpotNameKey.wire( species=species, exhibit=exhibit )

   parsed = ViewingSpotNameKey.parse_species_exhibit( wire )

   assert parsed == SpeciesExhibitKey.from_values( species, exhibit )


def Test_ParseSpeciesExhibit_TestInvalidKey_ExpectNone() -> None:
   wire = 'invalid'

   parsed = ViewingSpotNameKey.parse_species_exhibit( wire )

   assert parsed is None
