from __future__ import annotations

from datetime import date
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.giftshops.data_access.gift_shop_status_provider import GiftShopStatusProvider
from api.shared.date_values import DateValues
from api.shared.enums.position import Position

CLOSED_UNTIL_SPRING = 'Closed until spring.'
DATE_2026_10_01 = DateValues.date_key_string( date( 2026, 10, 1 ) )

GIFT_SHOP = TestPlaces.gift_shops.ZOOTIQUE
OTHER_GIFT_SHOP = 'Courtyard Kiosk'
CLOSED_MESSAGE = 'The Zootique is closed for the season.'
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
TODAY = DateValues.date_key_string( date( 2026, 11, 2 ) )

GIFT_SHOP_STATUS_SCHEMA = """
CREATE TABLE GiftShopStatus (
   GIFT_SHOP           TEXT NOT NULL PRIMARY KEY,
   IS_CLOSED           INTEGER NOT NULL,
   CLOSED_MESSAGE      TEXT,
   CLOSED_START        TEXT,
   CLOSED_END          TEXT,
   CLOSED_FOR_SEASON   INTEGER NOT NULL DEFAULT 0
);
"""


@pytest.fixture
def gift_shop_status_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( GIFT_SHOP_STATUS_SCHEMA )

   yield conn

   conn.close()


def _fetch_status_row( conn: sqlite3.Connection, gift_shop: str = GIFT_SHOP ) -> sqlite3.Row:
   return conn.execute(
      """   SELECT
               GIFT_SHOP,
               IS_CLOSED,
               CLOSED_MESSAGE,
               CLOSED_START,
               CLOSED_END,
               CLOSED_FOR_SEASON
            FROM GiftShopStatus
            WHERE GIFT_SHOP = ?;
      """,
      ( gift_shop, ) ).fetchone()


def Test_SaveClosedForSeason_TestNewGiftShop_ExpectPersistsSeasonRow(
      gift_shop_status_conn: sqlite3.Connection ) -> None:
   result = GiftShopStatusProvider.save_closed_for_season(
      gift_shop_status_conn,
      gift_shop=GIFT_SHOP,
      start_date=START_DATE,
      end_date=END_DATE,
      message=CLOSED_MESSAGE )

   assert result is True
   assert tuple( _fetch_status_row( gift_shop_status_conn ) ) == (
      GIFT_SHOP, 1, CLOSED_MESSAGE, START_DATE, END_DATE, 1 )


def Test_SaveClosedForSeason_TestExistingRow_ExpectReplacesWindow(
      gift_shop_status_conn: sqlite3.Connection ) -> None:
   GiftShopStatusProvider.save_closed_for_season(
      gift_shop_status_conn,
      gift_shop=GIFT_SHOP,
      start_date=START_DATE,
      end_date=END_DATE,
      message=CLOSED_MESSAGE )

   GiftShopStatusProvider.save_closed_for_season(
      gift_shop_status_conn,
      gift_shop=GIFT_SHOP,
      start_date=DATE_2026_10_01,
      end_date=None,
      message=CLOSED_UNTIL_SPRING )

   row = _fetch_status_row( gift_shop_status_conn )

   assert row[ 'CLOSED_START' ] == DATE_2026_10_01
   assert row[ 'CLOSED_END' ] == None
   assert row[ 'CLOSED_MESSAGE' ] == CLOSED_UNTIL_SPRING
   assert row[ 'CLOSED_FOR_SEASON' ] == 1


def Test_DeleteClosedForSeason_TestExistingRow_ExpectRemoved(
      gift_shop_status_conn: sqlite3.Connection ) -> None:
   GiftShopStatusProvider.save_closed_for_season(
      gift_shop_status_conn,
      gift_shop=GIFT_SHOP,
      start_date=START_DATE,
      end_date=None,
      message=CLOSED_MESSAGE )

   result = GiftShopStatusProvider.delete_closed_for_season(
      gift_shop_status_conn,
      gift_shop=GIFT_SHOP )

   assert result is True
   assert _fetch_status_row( gift_shop_status_conn ) == None


def Test_DeleteClosedForSeason_TestMissingRow_ExpectFalse(
      gift_shop_status_conn: sqlite3.Connection ) -> None:
   result = GiftShopStatusProvider.delete_closed_for_season(
      gift_shop_status_conn,
      gift_shop=GIFT_SHOP )

   assert result is False


def Test_FetchClosedForSeasonNames_TestExpiredAndCurrent_ExpectCurrentOnly(
      gift_shop_status_conn: sqlite3.Connection ) -> None:
   GiftShopStatusProvider.save_closed_for_season(
      gift_shop_status_conn,
      gift_shop=GIFT_SHOP,
      start_date=START_DATE,
      end_date=None,
      message=CLOSED_MESSAGE )
   GiftShopStatusProvider.save_closed_for_season(
      gift_shop_status_conn,
      gift_shop=OTHER_GIFT_SHOP,
      start_date=START_DATE,
      end_date=DATE_2026_10_01,
      message=CLOSED_MESSAGE )

   names = GiftShopStatusProvider.fetch_closed_for_season_names(
      gift_shop_status_conn,
      today=TODAY )

   assert names == [ GIFT_SHOP ]


def Test_FetchClosureRecords_TestSavedRows_ExpectAllSeasonClosures(
      gift_shop_status_conn: sqlite3.Connection ) -> None:
   GiftShopStatusProvider.save_closed_for_season(
      gift_shop_status_conn,
      gift_shop=GIFT_SHOP,
      start_date=START_DATE,
      end_date=END_DATE,
      message=CLOSED_MESSAGE )

   records = GiftShopStatusProvider.fetch_closure_records( gift_shop_status_conn )

   assert len( records ) == 1
   assert records[ Position.FIRST ].gift_shop == GIFT_SHOP
