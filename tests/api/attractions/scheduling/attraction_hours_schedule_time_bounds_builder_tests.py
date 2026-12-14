from __future__ import annotations

from datetime import date
from datetime import time

import pytest

from api.attractions.scheduling.attraction_hours_schedule_time_bounds import AttractionHoursScheduleTimeBounds
from api.attractions.scheduling.attraction_hours_schedule_time_bounds_builder import AttractionHoursScheduleTimeBoundsBuilder
from api.attractions.scheduling.attraction_hours_time_bounds import AttractionHoursTimeBounds
from api.shared.date_values import DateValues
from api.zoo_hours.data_access.zoo_hours_provider import ZooHoursProvider
from api.zoo_hours.data_access.zoo_hours_record import ZooHoursRecord

TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_11_00_AM = DateValues.display_time_string( time( 11, 0 ) )
TIME_4_00_PM = DateValues.display_time_string( time( 16, 0 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_6_00_PM = DateValues.display_time_string( time( 18, 0 ) )
TIME_7_00_PM = DateValues.display_time_string( time( 19, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )

WEEKDAY_OPERATING_DATE = DateValues.date_key_string( date( 2026, 6, 15 ) )
WEEKEND_OPERATING_DATE = DateValues.date_key_string( date( 2026, 6, 20 ) )
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )


def _zoo_hours_record(
      *,
      operating_date: str,
      open_time: str,
      close_time: str ) -> ZooHoursRecord:
   return ZooHoursRecord(
      operating_date=operating_date,
      early_admission_time=DateValues.display_time_string( time( 9, 0 ) ),
      open_time=open_time,
      last_admission_time=TIME_6_00_PM,
      close_time=close_time )


def Test_ResolveDateRange_TestExplicitDates_ExpectNormalizedRange() -> None:
   date_range = AttractionHoursScheduleTimeBoundsBuilder.resolve_date_range(
      START_DATE,
      END_DATE )

   assert date_range.start_date == START_DATE
   assert date_range.end_date == END_DATE


def Test_RecordsForDayKind_TestWeekdayAndWeekendRecords_ExpectFilteredByDayKind() -> None:
   weekday_record = _zoo_hours_record(
      operating_date=WEEKDAY_OPERATING_DATE,
      open_time=TIME_9_30_AM,
      close_time=TIME_7_00_PM )
   weekend_record = _zoo_hours_record(
      operating_date=WEEKEND_OPERATING_DATE,
      open_time=TIME_10_00_AM,
      close_time=TIME_6_00_PM )

   weekday_records = AttractionHoursScheduleTimeBoundsBuilder._records_for_day_kind(
      [ weekday_record, weekend_record ],
      weekend_or_holiday=False )
   weekend_records = AttractionHoursScheduleTimeBoundsBuilder._records_for_day_kind(
      [ weekday_record, weekend_record ],
      weekend_or_holiday=True )

   assert weekday_records == [ weekday_record ]
   assert weekend_records == [ weekend_record ]


def Test_TimesAreWithinBounds_TestValidTimes_ExpectTrue() -> None:
   bounds = AttractionHoursScheduleTimeBounds(
      weekday=AttractionHoursTimeBounds(
         open_time=TIME_9_30_AM,
         close_time=TIME_7_00_PM,
         operating_date=WEEKDAY_OPERATING_DATE ),
      weekend_holiday=AttractionHoursTimeBounds(
         open_time=TIME_10_00_AM,
         close_time=TIME_6_00_PM,
         operating_date=WEEKEND_OPERATING_DATE ),
   )

   result = AttractionHoursScheduleTimeBoundsBuilder.times_are_within_bounds(
      bounds,
      weekday_start_time=TIME_10_00_AM,
      weekday_end_time=TIME_4_00_PM,
      weekend_holiday_start_time=TIME_11_00_AM,
      weekend_holiday_end_time=TIME_5_00_PM )

   assert result


def Test_TimesAreWithinBounds_TestOutOfRangeWeekdayEnd_ExpectFalse() -> None:
   bounds = AttractionHoursScheduleTimeBounds(
      weekday=AttractionHoursTimeBounds(
         open_time=TIME_9_30_AM,
         close_time=TIME_7_00_PM,
         operating_date=WEEKDAY_OPERATING_DATE ),
      weekend_holiday=AttractionHoursTimeBounds(
         open_time=TIME_10_00_AM,
         close_time=TIME_6_00_PM,
         operating_date=WEEKEND_OPERATING_DATE ),
   )

   result = AttractionHoursScheduleTimeBoundsBuilder.times_are_within_bounds(
      bounds,
      weekday_start_time=TIME_10_00_AM,
      weekday_end_time=DateValues.display_time_string( time( 20, 0 ) ),
      weekend_holiday_start_time=TIME_11_00_AM,
      weekend_holiday_end_time=TIME_5_00_PM )

   assert not result


def Test_Fetch_TestWeekdayAndWeekendRecords_ExpectScheduleBounds(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   records = [
      _zoo_hours_record(
         operating_date=WEEKDAY_OPERATING_DATE,
         open_time=TIME_9_30_AM,
         close_time=TIME_7_00_PM ),
      _zoo_hours_record(
         operating_date=WEEKEND_OPERATING_DATE,
         open_time=TIME_10_00_AM,
         close_time=TIME_6_00_PM ),
   ]
   monkeypatch.setattr(
      ZooHoursProvider,
      'fetch_zoo_hours_records_between',
      lambda _conn, _start, _end: records )

   bounds = AttractionHoursScheduleTimeBoundsBuilder.fetch(
      None,
      start_date=START_DATE,
      end_date=END_DATE )

   assert bounds.weekday.open_time == TIME_9_30_AM
   assert bounds.weekday.close_time == TIME_7_00_PM
   assert bounds.weekend_holiday.open_time == TIME_10_00_AM
   assert bounds.weekend_holiday.close_time == TIME_6_00_PM


def Test_Fetch_TestMissingDayKindBounds_ExpectNone(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      ZooHoursProvider,
      'fetch_zoo_hours_records_between',
      lambda _conn, _start, _end: [
         _zoo_hours_record(
            operating_date=WEEKDAY_OPERATING_DATE,
            open_time=TIME_9_30_AM,
            close_time=TIME_7_00_PM ),
      ] )

   bounds = AttractionHoursScheduleTimeBoundsBuilder.fetch(
      None,
      start_date=START_DATE,
      end_date=END_DATE )

   assert bounds is None


def Test_HoursFallWithin_TestMissingDayKind_ExpectFalse(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      ZooHoursProvider,
      'fetch_zoo_hours_records_between',
      lambda _conn, _start, _end: [
         _zoo_hours_record(
            operating_date=WEEKDAY_OPERATING_DATE,
            open_time=TIME_9_30_AM,
            close_time=TIME_7_00_PM ),
      ] )

   within = AttractionHoursScheduleTimeBoundsBuilder.hours_fall_within(
      None,
      start_date=START_DATE,
      end_date=END_DATE,
      weekday_start_time=TIME_10_00_AM,
      weekday_end_time=TIME_4_00_PM,
      weekend_holiday_start_time=TIME_11_00_AM,
      weekend_holiday_end_time=TIME_5_00_PM )

   assert not within
