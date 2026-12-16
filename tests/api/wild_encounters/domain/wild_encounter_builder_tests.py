from __future__ import annotations

from api_test_support.test_places import TestPlaces

from api.wild_encounters.data_access.wild_encounter_record import WildEncounterRecord
from api.wild_encounters.domain.wild_encounter_builder import WildEncounterBuilder

GIRAFFE_FEEDING = TestPlaces.encounters.GIRAFFE_FEEDING
ZEBRA_ENCOUNTER = 'Zebra Encounter'

STATION_COORD = 0.0


def _encounter_record( *, name: str, meeting_spot: str = TestPlaces.exhibits.AFRICA_SAVANNA ) -> WildEncounterRecord:
   return WildEncounterRecord(
      name=name,
      meeting_spot=meeting_spot,
      link='https://example.com',
      maximum_duration=45,
      x_coord=STATION_COORD,
      y_coord=STATION_COORD,
      region='Africa' )


def Test_BuildDetails_TestNoIncludeFilter_ExpectAllEncountersSorted() -> None:
   zebra_encounter = _encounter_record( name=ZEBRA_ENCOUNTER )
   giraffe_feeding = _encounter_record( name=GIRAFFE_FEEDING )
   records = [ zebra_encounter, giraffe_feeding ]

   encounters = WildEncounterBuilder.build_details( records )

   assert [ encounter.name for encounter in encounters ] == [
      giraffe_feeding.name,
      zebra_encounter.name,
   ]


def Test_BuildDetails_TestIncludeFilter_ExpectMatchingEncounterOnly() -> None:
   giraffe_feeding = _encounter_record( name=GIRAFFE_FEEDING )
   zebra_encounter = _encounter_record( name=ZEBRA_ENCOUNTER )
   records = [ giraffe_feeding, zebra_encounter ]
   include = [ giraffe_feeding.name.lower() ]

   encounters = WildEncounterBuilder.build_details(
      records,
      wild_encounters_to_include=include )

   assert [ encounter.name for encounter in encounters ] == [ giraffe_feeding.name ]


def Test_BuildDetails_TestEmptyIncludeList_ExpectNoEncounters() -> None:
   giraffe_feeding = _encounter_record( name=GIRAFFE_FEEDING )
   records = [ giraffe_feeding ]

   encounters = WildEncounterBuilder.build_details(
      records,
      wild_encounters_to_include=[] )

   assert encounters == []
