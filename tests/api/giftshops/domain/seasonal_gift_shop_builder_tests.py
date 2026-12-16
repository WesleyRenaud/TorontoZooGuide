from __future__ import annotations

from datetime import date

from api_test_support.test_places import TestPlaces

from api.giftshops.data_access.gift_shop_closure_record import GiftShopClosureRecord
from api.giftshops.domain.seasonal_gift_shop import SeasonalGiftShop
from api.giftshops.domain.seasonal_gift_shop_builder import SeasonalGiftShopBuilder
from api.shared.date_values import DateValues

GORILLA_SHOP = 'Gorilla Shop'
KANGAROO_SHOP = 'Kangaroo Shop'

ZOOTIQUE = TestPlaces.gift_shops.ZOOTIQUE


def Test_Build_TestClosures_ExpectGiftShopNameStatusAndDates() -> None:
   gift_shops = SeasonalGiftShopBuilder.build(
      gift_shops=[ ZOOTIQUE, KANGAROO_SHOP ],
      closure_records=[
         GiftShopClosureRecord(
            gift_shop=ZOOTIQUE,
            closed_start=DateValues.date_key_string( date( 2026, 11, 2 ) ),
            closed_end=DateValues.date_key_string( date( 2026, 11, 30 ) ),
            closed_message=None,
            is_closed_for_season=True,
         ),
         GiftShopClosureRecord(
            gift_shop='Missing Start',
            closed_start=None,
            closed_end=None,
            closed_message=None,
            is_closed_for_season=True,
         ),
         GiftShopClosureRecord(
            gift_shop=GORILLA_SHOP,
            closed_start=DateValues.date_key_string( date( 2026, 10, 1 ) ),
            closed_end=None,
            closed_message=None,
            is_closed_for_season=True,
         ),
      ],
   )

   assert gift_shops == [
      SeasonalGiftShop(
         name=ZOOTIQUE,
         is_closed=True,
         start=date( 2026, 11, 2 ),
         end=date( 2026, 11, 30 ),
         closed_for_season=True,
      ),
      SeasonalGiftShop(
         name=KANGAROO_SHOP,
         is_closed=False,
         start=None,
         end=None,
         closed_for_season=False,
      ),
      SeasonalGiftShop(
         name=GORILLA_SHOP,
         is_closed=True,
         start=date( 2026, 10, 1 ),
         end=None,
         closed_for_season=True,
      ),
   ]


def Test_ClosedForSeasonOn_TestOpenEndedRange_ExpectOnlyCoveredDate() -> None:
   gift_shop = SeasonalGiftShop(
      name=ZOOTIQUE,
      is_closed=True,
      start=date( 2026, 11, 2 ),
      end=None,
      closed_for_season=True,
   )

   assert gift_shop.closed_for_season_on( date( 2026, 11, 2 ) )
   assert not gift_shop.closed_for_season_on( date( 2026, 11, 1 ) )
