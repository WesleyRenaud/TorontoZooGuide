from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces

from api.guardians.data_access.guardians_talk_schedule_record import GuardiansTalkScheduleRecord
from api.guardians.scheduling.guardians_talk_weekday_time_resolver import GuardiansTalkWeekdayTimeResolver
from api.shared.date_values import DateValues


STATION_COORD = 0.0
TALK_TIME = DateValues.display_time_string( time( 10, 0 ) )


def _schedule_record(
      *,
      monday: bool = True,
      tuesday: bool = False ) -> GuardiansTalkScheduleRecord:
   return GuardiansTalkScheduleRecord(
      name=TestPlaces.animals.AFRICAN_LION,
      location=TestPlaces.exhibits.AFRICA_SAVANNA,
      x_coord=STATION_COORD,
      y_coord=STATION_COORD,
      maximum_duration=30,
      schedule_start_date=DateValues.date_key_string( date( 2026, 6, 1 ) ),
      schedule_end_date=None,
      monday=monday,
      tuesday=tuesday,
      wednesday=False,
      thursday=False,
      friday=False,
      saturday=False,
      sunday=False,
      talk_time=TALK_TIME )


def Test_IncludesWeekday_TestScheduledMonday_ExpectTrue() -> None:
   schedule_record = _schedule_record( monday=True )

   result = GuardiansTalkWeekdayTimeResolver.includes_weekday(
      schedule_record,
      weekday=0 )

   assert result


def Test_IncludesWeekday_TestUnscheduledTuesday_ExpectFalse() -> None:
   schedule_record = _schedule_record( monday=True, tuesday=False )

   result = GuardiansTalkWeekdayTimeResolver.includes_weekday(
      schedule_record,
      weekday=1 )

   assert not result
