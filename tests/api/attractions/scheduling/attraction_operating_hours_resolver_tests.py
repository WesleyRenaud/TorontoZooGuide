from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces
import pytest

from api.attractions.data_access.attraction_provider import AttractionProvider
from api.attractions.data_access.attraction_record import AttractionRecord
from api.attractions.scheduling.attraction_operating_hours_resolver import AttractionOperatingHoursResolver
from api.shared.date_values import DateValues
from api.shared.operating_hours import OperatingHours

CONSERVATION_CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL
LEARN_MORE = 'Learn more'

WEEKDAY_VISIT_DATE = date( 2026, 6, 15 )
WEEKEND_VISIT_DATE = date( 2026, 6, 20 )
WEEKDAY_START_TIME = DateValues.display_time_string( time( 10, 0 ) )
WEEKDAY_END_TIME = DateValues.display_time_string( time( 16, 0 ) )
WEEKEND_START_TIME = DateValues.display_time_string( time( 11, 0 ) )
WEEKEND_END_TIME = DateValues.display_time_string( time( 17, 0 ) )
ZOO_OPEN_SECONDS = 9 * 3600
ZOO_CLOSE_SECONDS = 18 * 3600


def _attraction_record() -> AttractionRecord:
   return AttractionRecord(
      name=CONSERVATION_CAROUSEL,
      free_with_admission=True,
      description='Carousel',
      info_link='https://example.com',
      hyperlink_text=LEARN_MORE,
      x_coord=1.0,
      y_coord=2.0,
      region='Americas',
      weekday_start_time=WEEKDAY_START_TIME,
      weekday_end_time=WEEKDAY_END_TIME,
      weekend_holiday_start_time=WEEKEND_START_TIME,
      weekend_holiday_end_time=WEEKEND_END_TIME )


def Test_HasConfiguredOperatingHours_TestWeekdayTimes_ExpectTrue() -> None:
   result = AttractionOperatingHoursResolver.has_configured_operating_hours(
      _attraction_record(),
      visit_date=WEEKDAY_VISIT_DATE )

   assert result


def Test_OperatingHoursSeconds_TestWeekdayVisit_ExpectConfiguredHours() -> None:
   zoo_hours = OperatingHours(
      open_seconds=ZOO_OPEN_SECONDS,
      close_seconds=ZOO_CLOSE_SECONDS )

   hours = AttractionOperatingHoursResolver.operating_hours_seconds(
      _attraction_record(),
      visit_date=WEEKDAY_VISIT_DATE,
      zoo_operating_hours=zoo_hours )

   assert hours.open_seconds == 10 * 3600
   assert hours.close_seconds == 16 * 3600


def Test_OperatingHoursSeconds_TestWeekendVisit_ExpectWeekendConfiguredHours() -> None:
   zoo_hours = OperatingHours(
      open_seconds=ZOO_OPEN_SECONDS,
      close_seconds=ZOO_CLOSE_SECONDS )

   hours = AttractionOperatingHoursResolver.operating_hours_seconds(
      _attraction_record(),
      visit_date=WEEKEND_VISIT_DATE,
      zoo_operating_hours=zoo_hours )

   assert hours.open_seconds == 11 * 3600
   assert hours.close_seconds == 17 * 3600


def Test_OperatingHoursSeconds_TestMissingAttractionTimes_ExpectZooFallback() -> None:
   attraction_record = AttractionRecord(
      name=CONSERVATION_CAROUSEL,
      free_with_admission=True,
      description='Carousel',
      info_link='https://example.com',
      hyperlink_text=LEARN_MORE,
      x_coord=1.0,
      y_coord=2.0,
      region='Americas' )
   zoo_hours = OperatingHours(
      open_seconds=ZOO_OPEN_SECONDS,
      close_seconds=ZOO_CLOSE_SECONDS )

   hours = AttractionOperatingHoursResolver.operating_hours_seconds(
      attraction_record,
      visit_date=WEEKDAY_VISIT_DATE,
      zoo_operating_hours=zoo_hours )

   assert hours.open_seconds == ZOO_OPEN_SECONDS
   assert hours.close_seconds == ZOO_CLOSE_SECONDS


def Test_FetchConfiguredOperatingHoursSeconds_TestMissingRecord_ExpectNone(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      AttractionProvider,
      'fetch_attraction_record_for_calendar_day',
      lambda *_args, **_kwargs: None )
   zoo_hours = OperatingHours(
      open_seconds=ZOO_OPEN_SECONDS,
      close_seconds=ZOO_CLOSE_SECONDS )

   configured_operating_hours_seconds = AttractionOperatingHoursResolver.fetch_configured_operating_hours_seconds(
      None,
      CONSERVATION_CAROUSEL,
      visit_date=WEEKDAY_VISIT_DATE,
      zoo_operating_hours=zoo_hours )

   assert configured_operating_hours_seconds is None


def Test_FetchConfiguredOperatingHoursSeconds_TestNoConfiguredHours_ExpectNone(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   attraction_record = AttractionRecord(
      name=CONSERVATION_CAROUSEL,
      free_with_admission=True,
      description='Carousel',
      info_link='https://example.com',
      hyperlink_text=LEARN_MORE,
      x_coord=1.0,
      y_coord=2.0,
      region='Americas' )
   monkeypatch.setattr(
      AttractionProvider,
      'fetch_attraction_record_for_calendar_day',
      lambda *_args, **_kwargs: attraction_record )
   zoo_hours = OperatingHours(
      open_seconds=ZOO_OPEN_SECONDS,
      close_seconds=ZOO_CLOSE_SECONDS )

   configured_operating_hours_seconds = AttractionOperatingHoursResolver.fetch_configured_operating_hours_seconds(
      None,
      CONSERVATION_CAROUSEL,
      visit_date=WEEKDAY_VISIT_DATE,
      zoo_operating_hours=zoo_hours )

   assert configured_operating_hours_seconds is None


def Test_FetchConfiguredOperatingHoursSeconds_TestConfiguredHours_ExpectSeconds(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      AttractionProvider,
      'fetch_attraction_record_for_calendar_day',
      lambda *_args, **_kwargs: _attraction_record() )
   zoo_hours = OperatingHours(
      open_seconds=ZOO_OPEN_SECONDS,
      close_seconds=ZOO_CLOSE_SECONDS )

   hours = AttractionOperatingHoursResolver.fetch_configured_operating_hours_seconds(
      None,
      CONSERVATION_CAROUSEL,
      visit_date=WEEKDAY_VISIT_DATE,
      zoo_operating_hours=zoo_hours )

   assert hours is not None
   assert hours.open_seconds == 10 * 3600
   assert hours.close_seconds == 16 * 3600
