from __future__ import annotations

from datetime import date
from pathlib import Path
import sqlite3
from typing import NamedTuple

from api_test_support.test_places import TestPlaces
import pytest

from api.shared.date_values import DateValues
from api.shared.enums.item_type import ItemType
from tools.checks.attraction_temporary_closure_checker import AttractionTemporaryClosureChecker
from tools.checks.check_report import CheckReport
from tools.checks.gift_shop_temporary_closure_checker import GiftShopTemporaryClosureChecker
from tools.checks.restaurant_temporary_closure_checker import RestaurantTemporaryClosureChecker
from tools.checks.temporary_closure_reader import TemporaryClosureReader
from tools.checks.website_page import WebsitePage

CARIBOU_CAFE = 'Caribou Café'
CARIBOU_CAFE_IS_CLOSED_FOR_REPAIRS = 'Caribou Café is closed for repairs.'
DATE_2026_10_01 = DateValues.date_key_string( date( 2026, 10, 1 ) )
DATE_2026_11_01 = DateValues.date_key_string( date( 2026, 11, 1 ) )
DATE_2026_11_14 = DateValues.date_key_string( date( 2026, 11, 14 ) )
DATE_2026_11_15 = DateValues.date_key_string( date( 2026, 11, 15 ) )
DATE_2026_12_09 = DateValues.date_key_string( date( 2026, 12, 9 ) )
DATE_2026_12_15 = DateValues.date_key_string( date( 2026, 12, 15 ) )
DATE_2026_12_20 = DateValues.date_key_string( date( 2026, 12, 20 ) )
SPLASH_ISLAND = TestPlaces.attractions.SPLASH_ISLAND
SPLASH_ISLAND_IS_CLOSED_FOR_REPAIRS = 'Splash Island is closed for repairs.'
WATERSIDE_THEATRE = 'Waterside Theatre'
WATERSIDE_THEATRE_IS_CLOSED_FOR_REPAIRS = 'Waterside Theatre is closed for repairs.'
WILDLIFE_HEALTH_SCIENCE_CENTRE = 'Wildlife Health & Science Centre'
ZOOTIQUE_IS_CLOSED_FOR_REPAIRS = 'Zootique is closed for repairs.'

class ScheduleOverride( NamedTuple ):
   place: str
   start: str
   end: str | None
   is_closed: int
   message: str | None


TODAY = date( 2026, 11, 15 )
NAMES = {
   ItemType.ATTRACTION: [
      SPLASH_ISLAND,
      WATERSIDE_THEATRE,
      WILDLIFE_HEALTH_SCIENCE_CENTRE,
   ],
   ItemType.RESTAURANT: [ CARIBOU_CAFE ],
   ItemType.GIFT_SHOP: [ TestPlaces.gift_shops.ZOOTIQUE ],
}
TABLES = {
   ItemType.ATTRACTION: ( 'AttractionScheduleOverride', 'ATTRACTION' ),
   ItemType.RESTAURANT: ( 'RestaurantScheduleOverride', 'RESTAURANT' ),
   ItemType.GIFT_SHOP: ( 'GiftShopScheduleOverride', 'GIFT_SHOP' ),
}
SCHEMA = """
CREATE TABLE Attraction ( NAME TEXT PRIMARY KEY );
CREATE TABLE Restaurant ( NAME TEXT PRIMARY KEY );
CREATE TABLE GiftShop ( NAME TEXT PRIMARY KEY );

CREATE TABLE AttractionScheduleOverride (
   ATTRACTION TEXT NOT NULL,
   OVERRIDE_START_DATE TEXT NOT NULL,
   OVERRIDE_END_DATE TEXT,
   IS_CLOSED INTEGER NOT NULL,
   OVERRIDE_MESSAGE TEXT,
   PRIMARY KEY ( ATTRACTION, OVERRIDE_START_DATE )
);

CREATE TABLE RestaurantScheduleOverride (
   RESTAURANT TEXT NOT NULL,
   OVERRIDE_START_DATE TEXT NOT NULL,
   OVERRIDE_END_DATE TEXT,
   IS_CLOSED INTEGER NOT NULL,
   OVERRIDE_MESSAGE TEXT,
   PRIMARY KEY ( RESTAURANT, OVERRIDE_START_DATE )
);

CREATE TABLE GiftShopScheduleOverride (
   GIFT_SHOP TEXT NOT NULL,
   OVERRIDE_START_DATE TEXT NOT NULL,
   OVERRIDE_END_DATE TEXT,
   IS_CLOSED INTEGER NOT NULL,
   OVERRIDE_MESSAGE TEXT,
   PRIMARY KEY ( GIFT_SHOP, OVERRIDE_START_DATE )
);
"""


def page( boxes: list[ str ] ) -> str:
   body = ''.join( f'<div class="box">{ box }</div>' for box in boxes )
   return f'<h2 id="notices">Notices</h2>{ body }<h2 id="animals">Animals</h2>'


def box( title: str, description: str ) -> str:
   return f'<p><strong>{ title }</strong> { description }</p>'


def database( path: Path ) -> None:
   connection = sqlite3.connect( path )
   connection.executescript( SCHEMA )
   connection.executemany(
      'INSERT INTO Attraction ( NAME ) VALUES ( ? )',
      [ ( SPLASH_ISLAND, ), ( WATERSIDE_THEATRE, ) ],
   )
   connection.execute( 'INSERT INTO Restaurant ( NAME ) VALUES ( ? )', ( CARIBOU_CAFE, ) )
   connection.execute( 'INSERT INTO GiftShop ( NAME ) VALUES ( ? )', ( TestPlaces.gift_shops.ZOOTIQUE, ) )
   connection.commit()
   connection.close()


def insert_override(
      path: Path,
      kind: ItemType,
      place: str,
      message: str,
      start: str,
      end: str | None ) -> None:
   table, column = TABLES[ kind ]
   connection = sqlite3.connect( path )
   connection.execute(
      f"""   INSERT INTO { table } (
               { column },
               OVERRIDE_START_DATE,
               OVERRIDE_END_DATE,
               IS_CLOSED,
               OVERRIDE_MESSAGE
            ) VALUES ( ?, ?, ?, 1, ? )
      """,
      ( place, start, end, message ),
   )
   connection.commit()
   connection.close()


def overrides( path: Path ) -> list[ ScheduleOverride ]:
   connection = sqlite3.connect( path )
   loaded = []

   for table, column in TABLES.values():
      loaded.extend(
         connection.execute(
            f"""   SELECT
                     { column },
                     OVERRIDE_START_DATE,
                     OVERRIDE_END_DATE,
                     IS_CLOSED,
                     OVERRIDE_MESSAGE
                  FROM { table }
            """
         )
      )

   connection.close()
   return [ ScheduleOverride( *row ) for row in loaded ]


def notice( html: str, place: str ) -> str:
   for kind, names in NAMES.items():
      if place not in names:
         continue

      for item in TemporaryClosureReader.read(
            html,
            { name: name for name in names },
            kind,
            TODAY,
      ):
         if item.place == place:
            return item.message

   raise AssertionError( place )


def check(
      path: Path,
      html: str,
      monkeypatch: pytest.MonkeyPatch,
      checker: (
         type[ AttractionTemporaryClosureChecker ]
         | type[ RestaurantTemporaryClosureChecker ]
         | type[ GiftShopTemporaryClosureChecker ]
      ) ) -> int:
   monkeypatch.setattr( WebsitePage, 'fetch_text', lambda url: html )
   CheckReport.reset_fixed_count()
   return checker.check_schedules( path, TODAY )


def Test_CheckSchedules_TestNewNotice_ExpectMonthWindow(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   html = page( [
      box( 'Maintenance', SPLASH_ISLAND_IS_CLOSED_FOR_REPAIRS ),
   ] )

   result = check( database_path, html, monkeypatch, AttractionTemporaryClosureChecker )
   output = capsys.readouterr().out

   assert result == 0
   assert 'Photo: images/details/attractions/splash-island.png' in output
   assert overrides( database_path ) == [
      ScheduleOverride(
         SPLASH_ISLAND,
         DATE_2026_11_15,
         DATE_2026_12_15,
         1,
         notice( html, SPLASH_ISLAND ),
      ),
   ]


def Test_CheckSchedules_TestMissingNotice_ExpectOpened(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_override(
      database_path,
      ItemType.RESTAURANT,
      CARIBOU_CAFE,
      CARIBOU_CAFE_IS_CLOSED_FOR_REPAIRS,
      DATE_2026_11_01,
      DateValues.date_key_string( date( 2026, 12, 1 ) ),
   )

   result = check(
      database_path,
      page( [] ),
      monkeypatch,
      RestaurantTemporaryClosureChecker,
   )
   output = capsys.readouterr().out

   assert result == 0
   assert 'Photo: images/details/restaurants/caribou-cafe.png' in output
   assert overrides( database_path ) == [
      ScheduleOverride(
         CARIBOU_CAFE,
         DATE_2026_11_01,
         DATE_2026_11_14,
         1,
         CARIBOU_CAFE_IS_CLOSED_FOR_REPAIRS,
      ),
   ]


def Test_CheckSchedules_TestShortWindow_ExpectExtended(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   html = page( [
      box( 'Maintenance', ZOOTIQUE_IS_CLOSED_FOR_REPAIRS ),
   ] )
   message = notice( html, TestPlaces.gift_shops.ZOOTIQUE )
   insert_override(
      database_path,
      ItemType.GIFT_SHOP,
      TestPlaces.gift_shops.ZOOTIQUE,
      message,
      DATE_2026_11_01,
      DateValues.date_key_string( date( 2026, 11, 20 ) ),
   )

   result = check( database_path, html, monkeypatch, GiftShopTemporaryClosureChecker )
   output = capsys.readouterr().out

   assert result == 0
   assert 'Photo: images/details/gift-shops/zootique.png' in output
   assert overrides( database_path ) == [
      ScheduleOverride( TestPlaces.gift_shops.ZOOTIQUE, DATE_2026_11_01, DATE_2026_12_15, 1, message ),
   ]


def Test_CheckSchedules_TestChangedSentence_ExpectNewClosure(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   html = page( [
      box( 'Maintenance', 'Waterside Theatre is closed for a show change.' ),
   ] )
   insert_override(
      database_path,
      ItemType.ATTRACTION,
      WATERSIDE_THEATRE,
      WATERSIDE_THEATRE_IS_CLOSED_FOR_REPAIRS,
      DATE_2026_11_01,
      DATE_2026_12_15,
   )

   result = check( database_path, html, monkeypatch, AttractionTemporaryClosureChecker )
   output = capsys.readouterr().out

   assert result == 0
   assert 'Photo: images/details/attractions/waterside-theatre.png' in output
   assert overrides( database_path ) == [
      ScheduleOverride(
         WATERSIDE_THEATRE,
         DATE_2026_11_01,
         DATE_2026_11_14,
         1,
         WATERSIDE_THEATRE_IS_CLOSED_FOR_REPAIRS,
      ),
      (
         WATERSIDE_THEATRE,
         DATE_2026_11_15,
         DATE_2026_12_15,
         1,
         notice( html, WATERSIDE_THEATRE ),
      ),
   ]


def Test_CheckSchedules_TestSeasonAndRestroom_ExpectNoClosure(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   html = page( [
      box( 'Season', 'Splash Island is closed for the season.' ),
      box( 'Washroom', 'The Splash Island washroom is closed for repairs.' ),
   ] )

   result = check( database_path, html, monkeypatch, AttractionTemporaryClosureChecker )

   assert result == 0
   assert overrides( database_path ) == []


def Test_CheckSchedules_TestEndPastHorizon_ExpectNoChange(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   html = page( [
      box( 'Maintenance', ZOOTIQUE_IS_CLOSED_FOR_REPAIRS ),
   ] )
   message = notice( html, TestPlaces.gift_shops.ZOOTIQUE )
   insert_override(
      database_path,
      ItemType.GIFT_SHOP,
      TestPlaces.gift_shops.ZOOTIQUE,
      message,
      DATE_2026_11_01,
      DATE_2026_12_20,
   )

   result = check( database_path, html, monkeypatch, GiftShopTemporaryClosureChecker )

   assert result == 0
   assert overrides( database_path ) == [
      ScheduleOverride( TestPlaces.gift_shops.ZOOTIQUE, DATE_2026_11_01, DATE_2026_12_20, 1, message ),
   ]


def Test_CheckSchedules_TestNamedDay_ExpectThatDayOnly(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   connection = sqlite3.connect( database_path )
   connection.execute(
      'INSERT INTO Attraction ( NAME ) VALUES ( ? )',
      ( WILDLIFE_HEALTH_SCIENCE_CENTRE, ),
   )
   connection.commit()
   connection.close()
   html = page( [
      box(
         'Wednesday, December 9',
         'The Wildlife Health and Science Centre will close early at 1:00pm due to a private event.',
      ),
   ] )

   result = check( database_path, html, monkeypatch, AttractionTemporaryClosureChecker )
   output = capsys.readouterr().out
   message = notice( html, WILDLIFE_HEALTH_SCIENCE_CENTRE )

   assert result == 0
   assert DateValues.display_date_string( date( 2026, 12, 9 ) ) in output
   assert overrides( database_path ) == [
      ScheduleOverride( WILDLIFE_HEALTH_SCIENCE_CENTRE, DATE_2026_12_09, DATE_2026_12_09, 1, message ),
   ]

   again = check( database_path, html, monkeypatch, AttractionTemporaryClosureChecker )

   assert again == 0
   assert overrides( database_path ) == [
      ScheduleOverride( WILDLIFE_HEALTH_SCIENCE_CENTRE, DATE_2026_12_09, DATE_2026_12_09, 1, message ),
   ]


def Test_CheckSchedules_TestLapsedAndStillListedSplashIsland_ExpectEndExtendedStartKept(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   html = page( [ box( 'Maintenance', SPLASH_ISLAND_IS_CLOSED_FOR_REPAIRS ) ] )
   message = notice( html, SPLASH_ISLAND )
   insert_override(
      database_path,
      ItemType.ATTRACTION,
      SPLASH_ISLAND,
      message,
      DATE_2026_10_01,
      DATE_2026_11_01,
   )

   result = check(
      database_path,
      html,
      monkeypatch,
      AttractionTemporaryClosureChecker,
   )

   assert result == 0
   assert CheckReport.fixed_count == 1
   assert overrides( database_path ) == [
      ScheduleOverride( SPLASH_ISLAND, DATE_2026_10_01, DATE_2026_12_15, 1, message ),
   ]


def Test_CheckSchedules_TestLapsedAndStillListedCaribouCafe_ExpectEndExtendedStartKept(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   html = page( [ box( 'Maintenance', CARIBOU_CAFE_IS_CLOSED_FOR_REPAIRS ) ] )
   message = notice( html, CARIBOU_CAFE )
   insert_override(
      database_path,
      ItemType.RESTAURANT,
      CARIBOU_CAFE,
      message,
      DATE_2026_10_01,
      DATE_2026_11_01,
   )

   result = check(
      database_path,
      html,
      monkeypatch,
      RestaurantTemporaryClosureChecker,
   )

   assert result == 0
   assert CheckReport.fixed_count == 1
   assert overrides( database_path ) == [
      ScheduleOverride( CARIBOU_CAFE, DATE_2026_10_01, DATE_2026_12_15, 1, message ),
   ]


def Test_CheckSchedules_TestLapsedAndStillListedZootique_ExpectEndExtendedStartKept(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   html = page( [ box( 'Maintenance', ZOOTIQUE_IS_CLOSED_FOR_REPAIRS ) ] )
   message = notice( html, TestPlaces.gift_shops.ZOOTIQUE )
   insert_override(
      database_path,
      ItemType.GIFT_SHOP,
      TestPlaces.gift_shops.ZOOTIQUE,
      message,
      DATE_2026_10_01,
      DATE_2026_11_01,
   )

   result = check(
      database_path,
      html,
      monkeypatch,
      GiftShopTemporaryClosureChecker,
   )

   assert result == 0
   assert CheckReport.fixed_count == 1
   assert overrides( database_path ) == [
      ScheduleOverride( TestPlaces.gift_shops.ZOOTIQUE, DATE_2026_10_01, DATE_2026_12_15, 1, message ),
   ]


def Test_CheckSchedules_TestLapsedAndNotListedSplashIsland_ExpectUnchanged(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_override(
      database_path,
      ItemType.ATTRACTION,
      SPLASH_ISLAND,
      SPLASH_ISLAND_IS_CLOSED_FOR_REPAIRS,
      DATE_2026_10_01,
      DATE_2026_11_01,
   )
   before = overrides( database_path )

   result = check(
      database_path,
      page( [] ),
      monkeypatch,
      AttractionTemporaryClosureChecker,
   )

   assert result == 0
   assert CheckReport.fixed_count == 0
   assert overrides( database_path ) == before


def Test_CheckSchedules_TestLapsedAndNotListedCaribouCafe_ExpectUnchanged(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_override(
      database_path,
      ItemType.RESTAURANT,
      CARIBOU_CAFE,
      CARIBOU_CAFE_IS_CLOSED_FOR_REPAIRS,
      DATE_2026_10_01,
      DATE_2026_11_01,
   )
   before = overrides( database_path )

   result = check(
      database_path,
      page( [] ),
      monkeypatch,
      RestaurantTemporaryClosureChecker,
   )

   assert result == 0
   assert CheckReport.fixed_count == 0
   assert overrides( database_path ) == before


def Test_CheckSchedules_TestLapsedAndNotListedZootique_ExpectUnchanged(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_override(
      database_path,
      ItemType.GIFT_SHOP,
      TestPlaces.gift_shops.ZOOTIQUE,
      ZOOTIQUE_IS_CLOSED_FOR_REPAIRS,
      DATE_2026_10_01,
      DATE_2026_11_01,
   )
   before = overrides( database_path )

   result = check(
      database_path,
      page( [] ),
      monkeypatch,
      GiftShopTemporaryClosureChecker,
   )

   assert result == 0
   assert CheckReport.fixed_count == 0
   assert overrides( database_path ) == before


def Test_CheckSchedules_TestOpenEndedAndStillListedSplashIsland_ExpectUnchanged(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   html = page( [ box( 'Maintenance', SPLASH_ISLAND_IS_CLOSED_FOR_REPAIRS ) ] )
   message = notice( html, SPLASH_ISLAND )
   insert_override(
      database_path,
      ItemType.ATTRACTION,
      SPLASH_ISLAND,
      message,
      DATE_2026_10_01,
      None,
   )
   before = overrides( database_path )

   result = check(
      database_path,
      html,
      monkeypatch,
      AttractionTemporaryClosureChecker,
   )

   assert result == 0
   assert CheckReport.fixed_count == 0
   assert overrides( database_path ) == before


def Test_CheckSchedules_TestOpenEndedAndStillListedCaribouCafe_ExpectUnchanged(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   html = page( [ box( 'Maintenance', CARIBOU_CAFE_IS_CLOSED_FOR_REPAIRS ) ] )
   message = notice( html, CARIBOU_CAFE )
   insert_override(
      database_path,
      ItemType.RESTAURANT,
      CARIBOU_CAFE,
      message,
      DATE_2026_10_01,
      None,
   )
   before = overrides( database_path )

   result = check(
      database_path,
      html,
      monkeypatch,
      RestaurantTemporaryClosureChecker,
   )

   assert result == 0
   assert CheckReport.fixed_count == 0
   assert overrides( database_path ) == before


def Test_CheckSchedules_TestOpenEndedAndStillListedZootique_ExpectUnchanged(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   html = page( [ box( 'Maintenance', ZOOTIQUE_IS_CLOSED_FOR_REPAIRS ) ] )
   message = notice( html, TestPlaces.gift_shops.ZOOTIQUE )
   insert_override(
      database_path,
      ItemType.GIFT_SHOP,
      TestPlaces.gift_shops.ZOOTIQUE,
      message,
      DATE_2026_10_01,
      None,
   )
   before = overrides( database_path )

   result = check(
      database_path,
      html,
      monkeypatch,
      GiftShopTemporaryClosureChecker,
   )

   assert result == 0
   assert CheckReport.fixed_count == 0
   assert overrides( database_path ) == before
