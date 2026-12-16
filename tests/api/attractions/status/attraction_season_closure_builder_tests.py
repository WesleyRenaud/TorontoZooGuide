from __future__ import annotations

from datetime import date
from datetime import datetime

from api_test_support.test_places import TestPlaces

from api.app_string_provider import AppStringProvider
from api.attractions.data_access.attraction_closure_record import AttractionClosureRecord
from api.attractions.status.attraction_season_closure_builder import AttractionSeasonClosureBuilder
from api.shared.date_values import DateValues

DATE_2027_04_01 = DateValues.date_key_string( date( 2027, 4, 1 ) )

ATTRACTION_NAME = TestPlaces.attractions.CONSERVATION_CAROUSEL
CUSTOM_MESSAGE = 'Closed until the ride reopens in spring.'
START_DATE = DateValues.date_key_string( date( 2026, 11, 2 ) )
VISIT_DATE = date( 2026, 11, 2 )


def Test_Build_TestEmptyMessage_ExpectSeasonMessage() -> None:
   status = AttractionSeasonClosureBuilder.build(
      attraction=ATTRACTION_NAME,
      start_date=None,
      end_date=None,
      message='' )

   assert status.attraction == ATTRACTION_NAME
   assert status.start_date == datetime.now().date().isoformat()
   assert status.end_date is None
   assert status.is_closed_for_season is True
   assert status.message == AppStringProvider.format(
      'guestStatus.locations.closedForSeason',
      name=ATTRACTION_NAME )


def Test_Build_TestCustomMessage_ExpectMessageRetained() -> None:
   status = AttractionSeasonClosureBuilder.build(
      attraction=ATTRACTION_NAME,
      start_date=START_DATE,
      end_date=DATE_2027_04_01,
      message=CUSTOM_MESSAGE )

   assert status.start_date == START_DATE
   assert status.end_date == DATE_2027_04_01
   assert status.message == CUSTOM_MESSAGE


def Test_IsActiveOnDate_TestMissingDate_ExpectFalse() -> None:
   record = AttractionClosureRecord(
      attraction=ATTRACTION_NAME,
      closed_start=START_DATE,
      closed_end=None,
      closed_message=CUSTOM_MESSAGE,
      is_closed_for_season=True )

   assert AttractionSeasonClosureBuilder.is_active_on_date( record, None ) is False


def Test_IsActiveOnDate_TestMissingRecord_ExpectFalse() -> None:
   assert AttractionSeasonClosureBuilder.is_active_on_date( None, VISIT_DATE ) is False


def Test_IsActiveOnDate_TestInsideWindow_ExpectTrue() -> None:
   record = AttractionClosureRecord(
      attraction=ATTRACTION_NAME,
      closed_start=START_DATE,
      closed_end=None,
      closed_message=CUSTOM_MESSAGE,
      is_closed_for_season=True )

   assert AttractionSeasonClosureBuilder.is_active_on_date( record, VISIT_DATE ) is True
