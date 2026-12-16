from __future__ import annotations

from datetime import date

from api_test_support.test_places import TestPlaces

from api.attractions.data_access.attraction_closure_record import AttractionClosureRecord
from api.attractions.domain.attraction_info_link import AttractionInfoLink
from api.attractions.domain.seasonal_attraction import SeasonalAttraction
from api.attractions.domain.seasonal_attraction_builder import SeasonalAttractionBuilder
from api.shared.date_values import DateValues

GORILLA_CLIMB = 'Gorilla Climb'
KANGAROO_WALK_THRU = TestPlaces.attractions.KANGAROO_WALK_THRU

SPLASH = TestPlaces.attractions.SPLASH_ISLAND
LINK = 'https://www.torontozoo.com/tz/splash'


def Test_Build_TestClosures_ExpectAttractionNameStatusAndDates() -> None:
   attractions = SeasonalAttractionBuilder.build(
      attractions=[
         AttractionInfoLink( name=SPLASH, info_link=LINK ),
         AttractionInfoLink( name=KANGAROO_WALK_THRU, info_link='https://www.torontozoo.com/tz/kangaroo' ),
      ],
      closure_records=[
         AttractionClosureRecord(
            attraction=SPLASH,
            closed_start=DateValues.date_key_string( date( 2026, 11, 2 ) ),
            closed_end=DateValues.date_key_string( date( 2026, 11, 30 ) ),
            closed_message=None,
            is_closed_for_season=True,
         ),
         AttractionClosureRecord(
            attraction='Missing Start',
            closed_start=None,
            closed_end=None,
            closed_message=None,
            is_closed_for_season=True,
         ),
         AttractionClosureRecord(
            attraction=GORILLA_CLIMB,
            closed_start=DateValues.date_key_string( date( 2026, 10, 1 ) ),
            closed_end=None,
            closed_message=None,
            is_closed_for_season=True,
         ),
      ],
   )

   assert attractions == [
      SeasonalAttraction(
         name=SPLASH,
         info_link=LINK,
         is_closed=True,
         start=date( 2026, 11, 2 ),
         end=date( 2026, 11, 30 ),
         closed_for_season=True,
      ),
      SeasonalAttraction(
         name=KANGAROO_WALK_THRU,
         info_link='https://www.torontozoo.com/tz/kangaroo',
         is_closed=False,
         start=None,
         end=None,
         closed_for_season=False,
      ),
      SeasonalAttraction(
         name=GORILLA_CLIMB,
         info_link='',
         is_closed=True,
         start=date( 2026, 10, 1 ),
         end=None,
         closed_for_season=True,
      ),
   ]


def Test_ClosedForSeasonOn_TestOpenEndedRange_ExpectOnlyCoveredDate() -> None:
   attraction = SeasonalAttraction(
      name=SPLASH,
      info_link=LINK,
      is_closed=True,
      start=date( 2026, 11, 2 ),
      end=None,
      closed_for_season=True,
   )

   assert attraction.closed_for_season_on( date( 2026, 11, 1 ) ) is False
   assert attraction.closed_for_season_on( date( 2026, 11, 2 ) ) is True
