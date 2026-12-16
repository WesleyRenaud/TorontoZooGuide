from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.guardians.scheduling.guardians_talk_map_schedule_collapser import GuardiansTalkMapScheduleCollapser
from api.models.guardians_talk import GuardiansTalk
from api.shared.date_values import DateValues

POLAR_BEAR = 'Polar Bear'
TUNDRA_TREK = TestPlaces.exhibits.TUNDRA_TREK

def Test_Collapse_TestSameTalkAndLocation_ExpectMergesTimes() -> None:
   afternoon_polar_bear = GuardiansTalk(
      name=POLAR_BEAR,
      location=TUNDRA_TREK,
      x_coord=1.0,
      y_coord=2.0,
      start_time=DateValues.display_time_string( time( 14, 0 ) ) )
   morning_polar_bear = GuardiansTalk(
      name=POLAR_BEAR,
      location=TUNDRA_TREK,
      x_coord=1.0,
      y_coord=2.0,
      start_time=DateValues.display_time_string( time( 11, 0 ) ) )
   african_lion = GuardiansTalk(
      name=TestPlaces.animals.AFRICAN_LION,
      location=TestPlaces.exhibits.AFRICA_SAVANNA,
      x_coord=3.0,
      y_coord=4.0,
      start_time=DateValues.display_time_string( time( 10, 0 ) ) )
   talks = [ afternoon_polar_bear, morning_polar_bear, african_lion ]

   collapsed = GuardiansTalkMapScheduleCollapser.collapse( talks )

   polar_bear = next(
      talk for talk in collapsed if talk[ 'name' ] == morning_polar_bear.name )

   assert len( collapsed ) == 2
   assert polar_bear[ 'start_time' ] == morning_polar_bear.start_time
   assert polar_bear[ 'times' ] == [
      morning_polar_bear.start_time,
      afternoon_polar_bear.start_time,
   ]
   assert polar_bear[ 'end_time' ] is None
