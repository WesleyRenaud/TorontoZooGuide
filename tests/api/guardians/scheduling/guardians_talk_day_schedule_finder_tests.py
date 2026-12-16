from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.guardians.scheduling.guardians_talk_day_schedule_finder import GuardiansTalkDayScheduleFinder
from api.models.guardians_talk import GuardiansTalk
from api.shared.date_values import DateValues

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION

STATION_COORD = 0.0
TALK_TIME = DateValues.display_time_string( time( 10, 0 ) )


def _talk(
      *,
      name: str = AFRICAN_LION,
      start_time: str = TALK_TIME,
      is_available: bool = True,
      enclosure_name: str | None = None ) -> GuardiansTalk:
   return GuardiansTalk(
      name=name,
      location=TestPlaces.exhibits.AFRICA_SAVANNA,
      x_coord=STATION_COORD,
      y_coord=STATION_COORD,
      start_time=start_time,
      is_available=is_available,
      enclosure_name=enclosure_name )


def Test_FindOnDaySchedule_TestInvalidStartTime_ExpectNone() -> None:
   day_schedule = [ _talk() ]

   match = GuardiansTalkDayScheduleFinder.find_on_day_schedule(
      day_schedule,
      AFRICAN_LION,
      start_time='not-a-time',
      enclosure_name=None )

   assert match is None


def Test_FindOnDaySchedule_TestMatchingTalk_ExpectTalk() -> None:
   day_schedule = [ _talk() ]

   match = GuardiansTalkDayScheduleFinder.find_on_day_schedule(
      day_schedule,
      'african lion',
      start_time=TALK_TIME,
      enclosure_name=None )

   assert match is not None
   assert match.name == AFRICAN_LION
   assert match.start_time == TALK_TIME


def Test_FindOnDaySchedule_TestBlankTalkName_ExpectNone() -> None:
   day_schedule = [ _talk() ]

   match = GuardiansTalkDayScheduleFinder.find_on_day_schedule(
      day_schedule,
      '   ',
      start_time=TALK_TIME,
      enclosure_name=None )

   assert match is None


def Test_FindOnDaySchedule_TestWrongStartTime_ExpectNone() -> None:
   day_schedule = [ _talk() ]

   match = GuardiansTalkDayScheduleFinder.find_on_day_schedule(
      day_schedule,
      AFRICAN_LION,
      start_time=DateValues.display_time_string( time( 11, 0 ) ),
      enclosure_name=None )

   assert match is None


def Test_FindOnDaySchedule_TestDifferentEnclosure_ExpectNone() -> None:
   enclosure_name = TestPlaces.enclosures.OUTDOOR
   day_schedule = [ _talk( enclosure_name=enclosure_name ) ]

   match = GuardiansTalkDayScheduleFinder.find_on_day_schedule(
      day_schedule,
      AFRICAN_LION,
      start_time=TALK_TIME,
      enclosure_name=TestPlaces.exhibits.GIRAFFE_HOUSE )

   assert match is None


def Test_FindOnDaySchedule_TestUnavailableTalk_ExpectUnavailableMatch() -> None:
   day_schedule = [
      _talk(
         is_available=False,
         start_time=TALK_TIME ),
   ]

   match = GuardiansTalkDayScheduleFinder.find_on_day_schedule(
      day_schedule,
      AFRICAN_LION,
      start_time=TALK_TIME,
      enclosure_name=None )

   assert match is not None
   assert match.is_available is False
