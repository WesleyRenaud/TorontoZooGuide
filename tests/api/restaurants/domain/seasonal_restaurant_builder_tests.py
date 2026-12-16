from __future__ import annotations

from datetime import date

from api_test_support.test_places import TestPlaces

from api.restaurants.data_access.restaurant_closure_record import RestaurantClosureRecord
from api.restaurants.domain.restaurant_menu_link import RestaurantMenuLink
from api.restaurants.domain.seasonal_restaurant import SeasonalRestaurant
from api.restaurants.domain.seasonal_restaurant_builder import SeasonalRestaurantBuilder
from api.shared.date_values import DateValues

MISSING_START = 'Missing Start'
SAVANNA_SNACK_BAR = 'Savanna Snack Bar'
TUNDRA_TACOS = 'Tundra Tacos'

AFRICA = TestPlaces.restaurants.AFRICA_RESTAURANT
MENU_LINK = 'https://www.torontozoo.com/!/pdfs/food/africa.pdf'


def Test_Build_TestClosures_ExpectRestaurantNameStatusAndDates() -> None:
   restaurants = SeasonalRestaurantBuilder.build(
      restaurants=[
         RestaurantMenuLink( name=AFRICA, menu_link=MENU_LINK ),
         RestaurantMenuLink( name=SAVANNA_SNACK_BAR, menu_link='' ),
      ],
      closure_records=[
         RestaurantClosureRecord(
            restaurant=AFRICA,
            closed_start=DateValues.date_key_string( date( 2026, 11, 2 ) ),
            closed_end=DateValues.date_key_string( date( 2026, 11, 30 ) ),
            closed_message=None,
            is_closed_for_season=True,
         ),
         RestaurantClosureRecord(
            restaurant=MISSING_START,
            closed_start=None,
            closed_end=None,
            closed_message=None,
            is_closed_for_season=True,
         ),
         RestaurantClosureRecord(
            restaurant=TUNDRA_TACOS,
            closed_start=DateValues.date_key_string( date( 2026, 10, 1 ) ),
            closed_end=None,
            closed_message=None,
            is_closed_for_season=True,
         ),
      ],
   )

   assert restaurants == [
      SeasonalRestaurant(
         name=AFRICA,
         menu_link=MENU_LINK,
         is_closed=True,
         start=date( 2026, 11, 2 ),
         end=date( 2026, 11, 30 ),
         closed_for_season=True,
      ),
      SeasonalRestaurant(
         name=SAVANNA_SNACK_BAR,
         menu_link='',
         is_closed=False,
         start=None,
         end=None,
         closed_for_season=False,
      ),
      SeasonalRestaurant(
         name=MISSING_START,
         menu_link='',
         is_closed=True,
         start=None,
         end=None,
         closed_for_season=True,
      ),
      SeasonalRestaurant(
         name=TUNDRA_TACOS,
         menu_link='',
         is_closed=True,
         start=date( 2026, 10, 1 ),
         end=None,
         closed_for_season=True,
      ),
   ]


def Test_ClosedForSeasonOn_TestOpenEndedRange_ExpectOnlyCoveredDate() -> None:
   restaurant = SeasonalRestaurant(
      name=AFRICA,
      menu_link=MENU_LINK,
      is_closed=True,
      start=date( 2026, 11, 2 ),
      end=None,
      closed_for_season=True,
   )

   assert restaurant.closed_for_season_on( date( 2026, 11, 2 ) )
   assert not restaurant.closed_for_season_on( date( 2026, 11, 1 ) )


def Test_ClosedForSeasonOn_TestMissingStart_ExpectClosed() -> None:
   restaurant = SeasonalRestaurant(
      name=AFRICA,
      menu_link=MENU_LINK,
      is_closed=True,
      start=None,
      end=None,
      closed_for_season=True,
   )

   assert restaurant.closed_for_season_on( date( 2026, 11, 2 ) )
