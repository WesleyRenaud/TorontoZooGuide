from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces

from api.attractions.status.attraction_hours_schedule_status_builder import AttractionHoursScheduleStatusBuilder
from api.shared.date_values import DateValues


ATTRACTION_NAME = TestPlaces.attractions.CONSERVATION_CAROUSEL
SCHEDULE_START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
SCHEDULE_END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
WEEKDAY_START_TIME = DateValues.display_time_string( time( 10, 0 ) )
WEEKDAY_END_TIME = DateValues.display_time_string( time( 16, 0 ) )
WEEKEND_START_TIME = DateValues.display_time_string( time( 11, 0 ) )
WEEKEND_END_TIME = DateValues.display_time_string( time( 17, 0 ) )


def Test_BuildHoursSchedule_TestExplicitDates_ExpectScheduleFieldsRetained() -> None:
   schedule = AttractionHoursScheduleStatusBuilder.build_hours_schedule(
      attraction=ATTRACTION_NAME,
      start_date=SCHEDULE_START_DATE,
      end_date=SCHEDULE_END_DATE,
      weekday_start_time=WEEKDAY_START_TIME,
      weekday_end_time=WEEKDAY_END_TIME,
      weekend_holiday_start_time=WEEKEND_START_TIME,
      weekend_holiday_end_time=WEEKEND_END_TIME )

   assert schedule.attraction == ATTRACTION_NAME
   assert schedule.start_date == SCHEDULE_START_DATE
   assert schedule.end_date == SCHEDULE_END_DATE
   assert schedule.weekday_start_time == WEEKDAY_START_TIME
   assert schedule.weekday_end_time == WEEKDAY_END_TIME
   assert schedule.weekend_holiday_start_time == WEEKEND_START_TIME
   assert schedule.weekend_holiday_end_time == WEEKEND_END_TIME
