from __future__ import annotations

from collections.abc import Callable
from datetime import date
from pathlib import Path
import sys

import pytest

from tools.checks.animal_app_catalogue_not_on_website_checker import AnimalAppCatalogueNotOnWebsiteChecker
from tools.checks.animal_closure_off_display_extension_checker import AnimalClosureOffDisplayExtensionChecker
from tools.checks.animal_off_for_season_in_app_not_on_website_checker import AnimalOffForSeasonInAppNotOnWebsiteChecker
from tools.checks.animal_off_for_season_ramp_down_on_website_not_in_app_checker import AnimalOffForSeasonRampDownOnWebsiteNotInAppChecker
from tools.checks.animal_temporary_off_display_extension_checker import AnimalTemporaryOffDisplayExtensionChecker
from tools.checks.animal_temporary_off_display_in_app_not_on_website_checker import AnimalTemporaryOffDisplayInAppNotOnWebsiteChecker
from tools.checks.animal_temporary_off_display_on_website_not_in_app_checker import AnimalTemporaryOffDisplayOnWebsiteNotInAppChecker
from tools.checks.animal_website_catalogue_not_in_app_checker import AnimalWebsiteCatalogueNotInAppChecker
from tools.checks.attraction_list_checker import AttractionListChecker
from tools.checks.attraction_temporary_closure_checker import AttractionTemporaryClosureChecker
from tools.checks.attraction_window_checker import AttractionWindowChecker
from tools.checks.check_exit_code import CheckExitCode
from tools.checks.check_report_parser import CheckReportParser
from tools.checks.closure_viewing_alert_checker import ClosureViewingAlertChecker
from tools.checks.exhibit_season_checker import ExhibitSeasonChecker
from tools.checks.exhibit_temporary_closure_checker import ExhibitTemporaryClosureChecker
from tools.checks.gift_shop_list_checker import GiftShopListChecker
from tools.checks.gift_shop_temporary_closure_checker import GiftShopTemporaryClosureChecker
from tools.checks.gift_shop_window_checker import GiftShopWindowChecker
from tools.checks.guardians_talk_schedule_checker import GuardiansTalkScheduleChecker
from tools.checks.restaurant_list_checker import RestaurantListChecker
from tools.checks.restaurant_temporary_closure_checker import RestaurantTemporaryClosureChecker
from tools.checks.restaurant_window_checker import RestaurantWindowChecker
from tools.checks.restroom_notice_checker import RestroomNoticeChecker
from tools.checks.schedule_checker import ScheduleChecker
from tools.checks.seasonal_attraction_closure_checker import SeasonalAttractionClosureChecker
from tools.checks.seasonal_drinking_fountain_closure_checker import SeasonalDrinkingFountainClosureChecker
from tools.checks.seasonal_gift_shop_closure_checker import SeasonalGiftShopClosureChecker
from tools.checks.seasonal_restaurant_closure_checker import SeasonalRestaurantClosureChecker
from tools.checks.station_closure_checker import StationClosureChecker
from tools.checks.wild_encounter_schedule_checker import WildEncounterScheduleChecker
from tools.checks.zoo_event_checker import ZooEventChecker
from tools.checks.zoo_hours_checker import ZooHoursChecker
from tools.checks.zoomobile_route_checker import ZoomobileRouteChecker

APP_CATALOGUE = 'app catalogue'
APP_OFF_FOR_SEASON = 'app off for season'
CLOSURE_OFF_DISPLAY = 'closure off display'
TEMPORARY_OFF_DISPLAY = 'temporary off display'
TEMPORARY_OFF_DISPLAY_APP = 'temporary off display app'
TEMPORARY_OFF_DISPLAY_EXTENSION = 'temporary off display extension'
VIEWING_ALERTS = 'viewing alerts'
WEBSITE_CATALOGUE = 'website catalogue'
WEBSITE_OFF_FOR_SEASON = 'website off for season'

TODAY = date( 2026, 11, 2 )
CHECKS = (
   ( ScheduleChecker, 'check_exhibits' ),
   ( WildEncounterScheduleChecker, 'check_schedules' ),
   ( GuardiansTalkScheduleChecker, 'check_schedules' ),
   ( ScheduleChecker, 'check_closure_updates' ),
   ( ScheduleChecker, 'check_animals' ),
   ( RestroomNoticeChecker, 'check_schedules' ),
   ( StationClosureChecker, 'check_schedules' ),
   ( ZoomobileRouteChecker, 'check_schedules' ),
   ( ScheduleChecker, 'check_viewing_hours' ),
   ( ScheduleChecker, 'check_attractions' ),
   ( ScheduleChecker, 'check_restaurants' ),
   ( ScheduleChecker, 'check_gift_shops' ),
   ( SeasonalDrinkingFountainClosureChecker, 'check_schedules' ),
   ( AttractionListChecker, 'check_lists' ),
   ( ZooHoursChecker, 'check_lists' ),
   ( ZooEventChecker, 'check_schedules' ),
)


def install_checks(
      monkeypatch: pytest.MonkeyPatch,
      checks: list[ Callable[ [ Path, date ], int ] ] ) -> None:
   for ( owner, name ), check in zip( CHECKS, checks, strict=True ):
      monkeypatch.setattr( owner, name, check )


def check_clear( checked_database: Path, today: date ) -> int:
   return 0


def Test_CheckAnimals_TestBothOffDisplayCasesAndCatalog_ExpectOneCount(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   calls = []

   def check_website( database: Path, today: date ) -> list[ str ]:
      calls.append( WEBSITE_OFF_FOR_SEASON )
      return [ 'website' ]

   def check_app( database: Path, today: date ) -> list[ str ]:
      calls.append( APP_OFF_FOR_SEASON )
      return [ 'app', 'app' ]

   def check_closure( database: Path, today: date ) -> int:
      calls.append( CLOSURE_OFF_DISPLAY )
      return 0

   def check_temporary_extension( database: Path, today: date ) -> int:
      calls.append( TEMPORARY_OFF_DISPLAY_EXTENSION )
      return 0

   def check_temporary( database: Path, today: date ) -> int:
      calls.append( TEMPORARY_OFF_DISPLAY )
      return 0

   def check_temporary_app( database: Path, today: date ) -> int:
      calls.append( TEMPORARY_OFF_DISPLAY_APP )
      return 0

   def check_website_catalogue( database: Path, today: date ) -> int:
      calls.append( WEBSITE_CATALOGUE )
      return 4

   def check_app_catalogue( database: Path, today: date ) -> int:
      calls.append( APP_CATALOGUE )
      return 3

   def check_viewing_alerts( database: Path, today: date ) -> int:
      calls.append( VIEWING_ALERTS )
      return 0

   monkeypatch.setattr(
      AnimalOffForSeasonRampDownOnWebsiteNotInAppChecker,
      'category_lines',
      check_website,
   )
   monkeypatch.setattr( AnimalOffForSeasonInAppNotOnWebsiteChecker, 'category_lines', check_app )
   monkeypatch.setattr(
      AnimalClosureOffDisplayExtensionChecker,
      'check_schedules',
      check_closure,
   )
   monkeypatch.setattr(
      AnimalTemporaryOffDisplayExtensionChecker,
      'check_schedules',
      check_temporary_extension,
   )
   monkeypatch.setattr(
      AnimalTemporaryOffDisplayOnWebsiteNotInAppChecker,
      'check_schedules',
      check_temporary,
   )
   monkeypatch.setattr(
      AnimalTemporaryOffDisplayInAppNotOnWebsiteChecker,
      'check_schedules',
      check_temporary_app,
   )
   monkeypatch.setattr(
      AnimalWebsiteCatalogueNotInAppChecker,
      'check_lists',
      check_website_catalogue,
   )
   monkeypatch.setattr(
      AnimalAppCatalogueNotOnWebsiteChecker,
      'check_lists',
      check_app_catalogue,
   )
   monkeypatch.setattr(
      ClosureViewingAlertChecker,
      'check_schedules',
      check_viewing_alerts,
   )

   result = ScheduleChecker.check_animals( tmp_path / 'animals.db', TODAY )

   assert result == 10
   assert calls == [
      WEBSITE_OFF_FOR_SEASON,
      APP_OFF_FOR_SEASON,
      CLOSURE_OFF_DISPLAY,
      TEMPORARY_OFF_DISPLAY_EXTENSION,
      TEMPORARY_OFF_DISPLAY,
      TEMPORARY_OFF_DISPLAY_APP,
      WEBSITE_CATALOGUE,
      APP_CATALOGUE,
      VIEWING_ALERTS,
   ]


def Test_CheckRestaurants_TestClosureAndCatalog_ExpectOneCount(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   calls = []

   def check_closure( database: Path, today: date ) -> int:
      calls.append( 'closure' )
      return 1

   def check_catalog( database: Path, today: date ) -> int:
      calls.append( 'catalog' )
      return 4

   def check_windows( database: Path, today: date ) -> int:
      calls.append( 'windows' )
      return 0

   def check_temporary( database: Path, today: date ) -> int:
      calls.append( 'temporary' )
      return 7

   monkeypatch.setattr( SeasonalRestaurantClosureChecker, 'check_schedules', check_closure )
   monkeypatch.setattr( RestaurantListChecker, 'check_lists', check_catalog )
   monkeypatch.setattr( RestaurantWindowChecker, 'check_schedules', check_windows )
   monkeypatch.setattr( RestaurantTemporaryClosureChecker, 'check_schedules', check_temporary )

   result = ScheduleChecker.check_restaurants( tmp_path / 'animals.db', TODAY )

   assert result == 12
   assert calls == [ 'closure', 'catalog', 'windows', 'temporary' ]


def Test_CheckGiftShops_TestClosureAndCatalog_ExpectOneCount(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   calls = []

   def check_closure( database: Path, today: date ) -> int:
      calls.append( 'closure' )
      return 2

   def check_catalog( database: Path, today: date ) -> int:
      calls.append( 'catalog' )
      return 6

   def check_windows( database: Path, today: date ) -> int:
      calls.append( 'windows' )
      return 0

   def check_temporary( database: Path, today: date ) -> int:
      calls.append( 'temporary' )
      return 1

   monkeypatch.setattr( SeasonalGiftShopClosureChecker, 'check_schedules', check_closure )
   monkeypatch.setattr( GiftShopListChecker, 'check_lists', check_catalog )
   monkeypatch.setattr( GiftShopWindowChecker, 'check_schedules', check_windows )
   monkeypatch.setattr( GiftShopTemporaryClosureChecker, 'check_schedules', check_temporary )

   result = ScheduleChecker.check_gift_shops( tmp_path / 'animals.db', TODAY )

   assert result == 9
   assert calls == [ 'closure', 'catalog', 'windows', 'temporary' ]


def Test_CheckAttractions_TestClosureAndWindows_ExpectOneCount(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   calls = []

   def check_closure( database: Path, today: date ) -> int:
      calls.append( 'closure' )
      return 3

   def check_windows( database: Path, today: date ) -> int:
      calls.append( 'windows' )
      return 1

   def check_temporary( database: Path, today: date ) -> int:
      calls.append( 'temporary' )
      return 2

   monkeypatch.setattr( SeasonalAttractionClosureChecker, 'check_schedules', check_closure )
   monkeypatch.setattr( AttractionWindowChecker, 'check_schedules', check_windows )
   monkeypatch.setattr( AttractionTemporaryClosureChecker, 'check_schedules', check_temporary )

   result = ScheduleChecker.check_attractions( tmp_path / 'animals.db', TODAY )

   assert result == 6
   assert calls == [ 'closure', 'windows', 'temporary' ]


def Test_CheckExhibits_TestTemporaryThenSeason_ExpectOneCount(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   calls = []

   def check_temporary( database: Path, today: date ) -> int:
      calls.append( 'temporary' )
      return 2

   def check_season( database: Path, today: date ) -> int:
      calls.append( 'season' )
      return 3

   monkeypatch.setattr( ExhibitTemporaryClosureChecker, 'check_schedules', check_temporary )
   monkeypatch.setattr( ExhibitSeasonChecker, 'check_schedules', check_season )

   result = ScheduleChecker.check_exhibits( tmp_path / 'animals.db', TODAY )

   assert result == 5
   assert calls == [ 'temporary', 'season' ]


def Test_RunChecks_TestIssueCounts_ExpectSummary(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'

   def check_encounters( checked_database: Path, today: date ) -> int:
      print( 'encounters' )
      return 2

   def check_talks( checked_database: Path, today: date ) -> int:
      print( 'talks' )
      return 0

   def check_animals( checked_database: Path, today: date ) -> int:
      print( 'animals' )
      return 8

   def check_attractions( checked_database: Path, today: date ) -> int:
      print( 'attractions' )
      return 4

   def check_restaurants( checked_database: Path, today: date ) -> int:
      print( 'restaurants' )
      return 3

   def check_gift_shops( checked_database: Path, today: date ) -> int:
      print( 'gift shops' )
      return 5

   def check_drinking_fountains( checked_database: Path, today: date ) -> int:
      print( 'drinking fountains' )
      return 6

   def check_attraction_list( checked_database: Path, today: date ) -> int:
      print( 'attraction list' )
      return 8

   def check_zoo_hours( checked_database: Path, today: date ) -> int:
      print( 'zoo hours' )
      return 11

   def check_exhibits( checked_database: Path, today: date ) -> int:
      print( 'exhibits' )
      return 0

   install_checks( monkeypatch, [
      check_exhibits,
      check_encounters,
      check_talks,
      check_clear,
      check_animals,
      check_clear,
      check_clear,
      check_clear,
      check_clear,
      check_attractions,
      check_restaurants,
      check_gift_shops,
      check_drinking_fountains,
      check_attraction_list,
      check_zoo_hours,
      check_clear,
   ] )
   result = ScheduleChecker.run_checks( database, TODAY )
   output = capsys.readouterr().out

   assert result == 1
   assert output.index( 'exhibits\n' ) < output.index( 'encounters\n' )
   assert output.index( 'encounters\n' ) < output.index( 'talks\n' )
   assert output.index( 'talks\n' ) < output.index( 'animals\n' )
   assert output.index( 'animals\n' ) < output.index( 'attractions\n' )
   assert output.index( 'attractions\n' ) < output.index( 'restaurants\n' )
   assert output.index( 'restaurants\n' ) < output.index( 'gift shops\n' )
   assert output.index( 'gift shops\n' ) < output.index( 'drinking fountains\n' )
   assert output.index( 'drinking fountains\n' ) < output.index( 'attraction list\n' )
   assert output.index( 'attraction list\n' ) < output.index( 'zoo hours\n' )
   assert output.endswith(
      CheckReportParser.format_fixed_count( 0 ) + '\n'
      '\n'
      + CheckReportParser.format_counts(
         encounters=2,
         animals=8,
         attractions=4,
         restaurants=3,
         gift_shops=5,
         drinking_fountains=6,
         attraction_list=8,
         zoo_hours=11,
      )
      + '\n'
      '\n'
      + CheckReportParser.format_error_count( 47 )
      + '\n'
   )


def Test_RunChecks_TestNoIssues_ExpectSuccess(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   install_checks( monkeypatch, [ check_clear ] * len( CHECKS ) )
   result = ScheduleChecker.run_checks( database, TODAY )
   output = capsys.readouterr().out

   assert result == 0
   assert output == (
      CheckReportParser.format_fixed_count( 0 ) + '\n'
      '\n'
      + CheckReportParser.format_counts()
      + '\n'
      '\n'
      + CheckReportParser.format_error_count( 0 )
      + '\n'
   )


def Test_RunChecks_TestOneIssue_ExpectSingularError(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'

   def check_encounters( checked_database: Path, today: date ) -> int:
      return 1

   checks = [ check_clear ] * len( CHECKS )
   checks[ 1 ] = check_encounters
   install_checks( monkeypatch, checks )
   result = ScheduleChecker.run_checks( database, TODAY )
   output = capsys.readouterr().out

   assert result == 1
   assert output.endswith( '\n' + CheckReportParser.format_error_count( 1 ) + '\n' )


def Test_Main_TestCheckCrashesAfterWritingDatabase_ExpectDatabaseRestored(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   database.write_bytes( b'original' )

   def crash_after_write( checked_database: Path, today: date ) -> int:
      checked_database.write_bytes( b'partially fixed' )
      raise RuntimeError( 'curl: (28)' )

   monkeypatch.setattr( sys, 'argv', [ 'schedule_checker', '--database', str( database ) ] )
   monkeypatch.setattr( ScheduleChecker, 'run_checks', crash_after_write )

   with pytest.raises( RuntimeError ):
      ScheduleChecker.main()

   assert database.read_bytes() == b'original'


def Test_Main_TestChecksFinish_ExpectDatabaseChangesKept(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   database.write_bytes( b'original' )

   def finish_after_write( checked_database: Path, today: date ) -> int:
      checked_database.write_bytes( b'fixed' )
      return 0

   monkeypatch.setattr( sys, 'argv', [ 'schedule_checker', '--database', str( database ) ] )
   monkeypatch.setattr( ScheduleChecker, 'run_checks', finish_after_write )

   assert ScheduleChecker.main() == 0
   assert database.read_bytes() == b'fixed'


def Test_Main_TestSystemExitAfterWritingDatabase_ExpectRestoredDatabase(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   database.write_bytes( b'original' )

   def exit_after_write( checked_database: Path, today: date ) -> int:
      checked_database.write_bytes( b'partially fixed' )
      raise SystemExit( CheckExitCode.COULD_NOT_FINISH )

   monkeypatch.setattr( sys, 'argv', [ 'schedule_checker', '--database', str( database ) ] )
   monkeypatch.setattr( ScheduleChecker, 'run_checks', exit_after_write )

   with pytest.raises( SystemExit ) as exit_info:
      ScheduleChecker.main()

   assert exit_info.value.code == CheckExitCode.COULD_NOT_FINISH
   assert database.read_bytes() == b'original'
