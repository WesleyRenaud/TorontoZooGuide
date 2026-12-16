from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.models.wild_encounter import WildEncounter
from api.shared.date_values import DateValues
from api.wild_encounters.domain.wild_encounter_sort_builder import WildEncounterSortBuilder

GIRAFFE_FEEDING = TestPlaces.encounters.GIRAFFE_FEEDING
TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )

def Test_SortByNameAndStartTime_TestMixedNamesAndTimes_ExpectSortedList() -> None:
   afternoon_zebra = WildEncounter(
      name='Zebra Encounter',
      meeting_spot='Africa',
      link='',
      start_time=TIME_2_00_PM )
   afternoon_giraffe = WildEncounter(
      name=GIRAFFE_FEEDING,
      meeting_spot='Africa',
      link='',
      start_time=TIME_2_00_PM )
   morning_giraffe = WildEncounter(
      name=GIRAFFE_FEEDING,
      meeting_spot='Africa',
      link='',
      start_time=DateValues.display_time_string( time( 10, 0 ) ) )
   wild_encounters = [ afternoon_zebra, afternoon_giraffe, morning_giraffe ]

   WildEncounterSortBuilder.sort_by_name_and_start_time( wild_encounters )

   assert [
      ( encounter.name, encounter.start_time )
      for encounter in wild_encounters
   ] == [
      ( morning_giraffe.name, morning_giraffe.start_time ),
      ( afternoon_giraffe.name, afternoon_giraffe.start_time ),
      ( afternoon_zebra.name, afternoon_zebra.start_time ),
   ]
