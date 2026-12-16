from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces
import pytest

from api.shared.date_values import DateValues
from tools.checks.attraction_hours_reader import AttractionHoursReader

OPEN_DAILY = 'Open Daily'
OPEN_WEEKENDS_HOLIDAYS = 'Open Weekends & Holidays'
SPLASH_ISLAND = TestPlaces.attractions.SPLASH_ISLAND
STRONG_10_00AM_4_30PM_STRONG_STRONG_WEATHER_PERMIT = '<strong>10:00am - 4:30pm</strong><strong>Weather Permitting</strong>'
STRONG_10_30AM_6_00PM_STRONG = '<strong>10:30am - 6:00pm</strong>'
STRONG_DURING_ZOO_HOURS_STRONG = '<strong>During Zoo Hours</strong>'
STRONG_WEATHER_PERMITTING_STRONG = '<strong>Weather Permitting</strong>'
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_10_30_AM = DateValues.display_time_string( time( 10, 30 ) )
TIME_11_00_AM = DateValues.display_time_string( time( 11, 0 ) )
TIME_4_00_PM = DateValues.display_time_string( time( 16, 0 ) )
TIME_4_30_PM = DateValues.display_time_string( time( 16, 30 ) )
TIME_6_00_PM = DateValues.display_time_string( time( 18, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )
TUNDRAAIR_RIDE = 'TundraAir Ride'

def _card( title: str, status: str, extra: str = '' ) -> str:
   return (
      f'<a class="col3" href="/tz/{ title }">'
      f'<div class="col3title">{ title }</div>'
      f'<span class="opentxt">{ status }</span>{ extra }</a>'
   )


def Test_Parse_TestLabeledWeekdayAndWeekend_ExpectBothPairs() -> None:
   card = _card(
      TestPlaces.transportation.ZOOMMOBILE,
      OPEN_DAILY,
      '<strong>Weekdays: 10:00am - 4:00pm Weekends/Holidays: 10:00am - 5:30pm</strong>',
   )
   hours = AttractionHoursReader.parse( card, card )

   assert hours != None
   assert hours.weekday_opens == TIME_10_00_AM
   assert hours.weekday_closes == TIME_4_00_PM
   assert hours.weekend_opens == TIME_10_00_AM
   assert hours.weekend_closes == DateValues.display_time_string( time( 17, 30 ) )


def Test_Parse_TestFridayAndWeekend_ExpectFridayOnWeekdays() -> None:
   card = _card(
      TUNDRAAIR_RIDE,
      'Open Fridays/Weekends/Holidays',
      '<strong>Fridays: 11:00am - 4:30pm Weekends/Holidays: 11:00am - 6:00pm</strong>',
   )
   hours = AttractionHoursReader.parse( card, card )

   assert hours != None
   assert hours.weekday_opens == TIME_11_00_AM
   assert hours.weekday_closes == TIME_4_30_PM
   assert hours.weekend_opens == TIME_11_00_AM
   assert hours.weekend_closes == TIME_6_00_PM


def Test_Parse_TestWeekdaysAfterFriday_ExpectWeekdayLabel() -> None:
   card = _card(
      TUNDRAAIR_RIDE,
      OPEN_DAILY,
      '<strong>Fridays: 11:00am - 4:30pm Weekdays: 10:00am - 6:00pm</strong>',
   )
   hours = AttractionHoursReader.parse( card, card )

   assert hours != None
   assert hours.weekday_opens == TIME_10_00_AM
   assert hours.weekday_closes == TIME_6_00_PM


def Test_Parse_TestSingleWeekendSpan_ExpectWeekendOnly() -> None:
   card = _card(
      SPLASH_ISLAND,
      'Open Weekends Until September 29',
      '<strong>11:00am - 5:00pm</strong>',
   )
   hours = AttractionHoursReader.parse( card, card )

   assert hours != None
   assert hours.weekday_opens == None
   assert hours.weekend_opens == TIME_11_00_AM
   assert hours.weekend_closes == DateValues.display_time_string( time( 17, 0 ) )


def Test_Parse_TestSingleDailySpan_ExpectBothPairs() -> None:
   card = _card(
      SPLASH_ISLAND,
      OPEN_DAILY,
      STRONG_10_30AM_6_00PM_STRONG,
   )
   hours = AttractionHoursReader.parse( card, card )

   assert hours != None
   assert hours.weekday_opens == TIME_10_30_AM
   assert hours.weekday_closes == TIME_6_00_PM
   assert hours.weekend_opens == TIME_10_30_AM
   assert hours.weekend_closes == TIME_6_00_PM


def Test_Parse_TestWordTo_ExpectWeekendSpan() -> None:
   card = _card(
      'Gorilla Climb Ropes Course',
      'Open Weekends/Holidays',
      '<strong>11:00am to 6:00pm</strong>',
   )
   hours = AttractionHoursReader.parse( card, card )

   assert hours != None
   assert hours.weekday_opens == None
   assert hours.weekend_opens == TIME_11_00_AM
   assert hours.weekend_closes == TIME_6_00_PM


def Test_Parse_TestDuringZooHours_ExpectHeaderPairs() -> None:
   card = _card( TestPlaces.exhibits.KIDS_ZOO, OPEN_DAILY, STRONG_DURING_ZOO_HOURS_STRONG )
   page = 'Weekdays: 9:30am - 4:30pm Weekends: 9:30am - 6:00pm' + card
   hours = AttractionHoursReader.parse( card, page )

   assert hours != None
   assert hours.weekday_opens == TIME_9_30_AM
   assert hours.weekday_closes == TIME_4_30_PM
   assert hours.weekend_opens == TIME_9_30_AM
   assert hours.weekend_closes == TIME_6_00_PM


def Test_Parse_TestDailyHeader_ExpectBothPairs() -> None:
   card = _card( 'Greenhouse', OPEN_DAILY, STRONG_DURING_ZOO_HOURS_STRONG )
   page = 'Daily 9:30am – 4:30pm' + card
   hours = AttractionHoursReader.parse( card, page )

   assert hours != None
   assert hours.weekday_opens == TIME_9_30_AM
   assert hours.weekday_closes == TIME_4_30_PM
   assert hours.weekend_opens == TIME_9_30_AM
   assert hours.weekend_closes == TIME_4_30_PM


def Test_Parse_TestWeatherPermitting_ExpectNoHours() -> None:
   card = _card( TestPlaces.transportation.ZOOMMOBILE, OPEN_DAILY, STRONG_WEATHER_PERMITTING_STRONG )

   assert AttractionHoursReader.parse( card, card ) == None


def Test_Parse_TestTimesMayVary_ExpectNoHours() -> None:
   card = _card(
      TestPlaces.attractions.KANGAROO_WALK_THRU,
      OPEN_WEEKENDS_HOLIDAYS,
      '<strong>Times May Vary</strong>',
   )

   assert AttractionHoursReader.parse( card, card ) == None


def Test_Parse_TestCommentedHours_ExpectNoHours() -> None:
   card = _card(
      SPLASH_ISLAND,
      OPEN_DAILY,
      '<!-- <b>10:30am - 6:00pm</b> --><strong>Weather Permitting</strong>',
   )

   assert AttractionHoursReader.parse( card, card ) == None


def Test_Parse_TestClosedForTheSeason_ExpectNoHours() -> None:
   card = _card(
      SPLASH_ISLAND,
      'Closed for the Season',
      STRONG_10_30AM_6_00PM_STRONG,
   )

   assert AttractionHoursReader.parse( card, card ) == None


def Test_Parse_TestWeekendStatusOnDescription_ExpectWeekendOnly() -> None:
   description = STRONG_10_00AM_4_30PM_STRONG_STRONG_WEATHER_PERMIT
   hours = AttractionHoursReader.parse(
      description,
      description,
      OPEN_WEEKENDS_HOLIDAYS,
   )

   assert hours != None
   assert hours.weekday_opens == None
   assert hours.weekend_opens == TIME_10_00_AM
   assert hours.weekend_closes == TIME_4_30_PM


def Test_Parse_TestClockWithoutSpace_ExpectHours() -> None:
   description = '<strong>10:00am-4:00pm</strong>'
   hours = AttractionHoursReader.parse( description, description, OPEN_WEEKENDS_HOLIDAYS )

   assert hours != None
   assert hours.weekend_opens == TIME_10_00_AM
   assert hours.weekend_closes == TIME_4_00_PM


def Test_Published_TestTourDescription_ExpectWeekendHours( monkeypatch: pytest.MonkeyPatch ) -> None:
   def tour_description( cls: type, href: str ) -> str:
      return STRONG_10_00AM_4_30PM_STRONG_STRONG_WEATHER_PERMIT

   monkeypatch.setattr(
      AttractionHoursReader,
      'tour_description',
      classmethod( tour_description ),
   )
   card = _card(
      TestPlaces.attractions.CONSERVATION_CAROUSEL,
      OPEN_WEEKENDS_HOLIDAYS,
      STRONG_WEATHER_PERMITTING_STRONG,
   )
   hours = AttractionHoursReader.published( card, card, '/tickets/carousel' )

   assert hours != None
   assert hours.weekday_opens == None
   assert hours.weekend_opens == TIME_10_00_AM
   assert hours.weekend_closes == TIME_4_30_PM
