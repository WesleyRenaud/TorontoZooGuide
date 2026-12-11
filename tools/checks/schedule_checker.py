from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from .animal_app_catalogue_not_on_website_checker import AnimalAppCatalogueNotOnWebsiteChecker
from .animal_closure_off_display_extension_checker import AnimalClosureOffDisplayExtensionChecker
from .animal_off_for_season_in_app_not_on_website_checker import AnimalOffForSeasonInAppNotOnWebsiteChecker
from .animal_off_for_season_ramp_down_on_website_not_in_app_checker import AnimalOffForSeasonRampDownOnWebsiteNotInAppChecker
from .animal_temporary_off_display_extension_checker import AnimalTemporaryOffDisplayExtensionChecker
from .animal_temporary_off_display_in_app_not_on_website_checker import AnimalTemporaryOffDisplayInAppNotOnWebsiteChecker
from .animal_temporary_off_display_on_website_not_in_app_checker import AnimalTemporaryOffDisplayOnWebsiteNotInAppChecker
from .animal_website_catalogue_not_in_app_checker import AnimalWebsiteCatalogueNotInAppChecker
from api.app_string_provider import AppStringProvider
from api.shared.date_values import DateValues
from .attraction_list_checker import AttractionListChecker
from .attraction_temporary_closure_checker import AttractionTemporaryClosureChecker
from .attraction_window_checker import AttractionWindowChecker
from .check_args_parser import CheckArgsParser
from .check_exit_code import CheckExitCode
from .check_report import CheckReport
from .check_report_parser import CheckReportParser
from .closure_update_checker import ClosureUpdateChecker
from .closure_viewing_alert_checker import ClosureViewingAlertChecker
from .exhibit_season_checker import ExhibitSeasonChecker
from .exhibit_temporary_closure_checker import ExhibitTemporaryClosureChecker
from .gift_shop_list_checker import GiftShopListChecker
from .gift_shop_temporary_closure_checker import GiftShopTemporaryClosureChecker
from .gift_shop_window_checker import GiftShopWindowChecker
from .guardians_talk_schedule_checker import GuardiansTalkScheduleChecker
from .restaurant_list_checker import RestaurantListChecker
from .restaurant_temporary_closure_checker import RestaurantTemporaryClosureChecker
from .restaurant_window_checker import RestaurantWindowChecker
from .restroom_notice_checker import RestroomNoticeChecker
from .seasonal_attraction_closure_checker import SeasonalAttractionClosureChecker
from .seasonal_drinking_fountain_closure_checker import SeasonalDrinkingFountainClosureChecker
from .seasonal_gift_shop_closure_checker import SeasonalGiftShopClosureChecker
from .seasonal_restaurant_closure_checker import SeasonalRestaurantClosureChecker
from .station_closure_checker import StationClosureChecker
from .viewing_hours_checker import ViewingHoursChecker
from .wild_encounter_schedule_checker import WildEncounterScheduleChecker
from .zoo_event_checker import ZooEventChecker
from .zoo_hours_checker import ZooHoursChecker
from .zoomobile_route_checker import ZoomobileRouteChecker


class ScheduleChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse( AppStringProvider.format( 'reports.schedule.description' ) )


   @classmethod
   def check_exhibits( cls, database: Path, today: date ) -> int:
      return (
         ExhibitTemporaryClosureChecker.check_schedules( database, today )
         + ExhibitSeasonChecker.check_schedules( database, today )
      )


   @classmethod
   def check_animals( cls, database: Path, today: date ) -> int:
      return (
         AnimalOffForSeasonRampDownOnWebsiteNotInAppChecker.check_schedules( database, today )
         + AnimalOffForSeasonInAppNotOnWebsiteChecker.check_schedules( database, today )
         + AnimalClosureOffDisplayExtensionChecker.check_schedules( database, today )
         + AnimalTemporaryOffDisplayExtensionChecker.check_schedules( database, today )
         + AnimalTemporaryOffDisplayOnWebsiteNotInAppChecker.check_schedules( database, today )
         + AnimalTemporaryOffDisplayInAppNotOnWebsiteChecker.check_schedules( database, today )
         + AnimalWebsiteCatalogueNotInAppChecker.check_lists( database, today )
         + AnimalAppCatalogueNotOnWebsiteChecker.check_lists( database, today )
         + ClosureViewingAlertChecker.check_schedules( database, today )
      )


   @classmethod
   def check_closure_updates( cls, database: Path, today: date ) -> int:
      return ClosureUpdateChecker.check_schedules( database, today )


   @classmethod
   def check_viewing_hours( cls, database: Path, today: date ) -> int:
      return ViewingHoursChecker.check_schedules( database, today )


   @classmethod
   def check_attractions( cls, database: Path, today: date ) -> int:
      return (
         SeasonalAttractionClosureChecker.check_schedules( database, today )
         + AttractionWindowChecker.check_schedules( database, today )
         + AttractionTemporaryClosureChecker.check_schedules( database, today )
      )


   @classmethod
   def check_restaurants( cls, database: Path, today: date ) -> int:
      return (
         SeasonalRestaurantClosureChecker.check_schedules( database, today )
         + RestaurantListChecker.check_lists( database, today )
         + RestaurantWindowChecker.check_schedules( database, today )
         + RestaurantTemporaryClosureChecker.check_schedules( database, today )
      )


   @classmethod
   def check_gift_shops( cls, database: Path, today: date ) -> int:
      return (
         SeasonalGiftShopClosureChecker.check_schedules( database, today )
         + GiftShopListChecker.check_lists( database, today )
         + GiftShopWindowChecker.check_schedules( database, today )
         + GiftShopTemporaryClosureChecker.check_schedules( database, today )
      )


   @classmethod
   def run_checks( cls, database: Path, today: date ) -> int:
      CheckReport.reset_fixed_count()
      exhibit_issues = cls.check_exhibits( database, today )
      encounter_issues = WildEncounterScheduleChecker.check_schedules( database, today )
      talk_issues = GuardiansTalkScheduleChecker.check_schedules( database, today )
      closure_update_issues = cls.check_closure_updates( database, today )
      animal_issues = cls.check_animals( database, today )
      restroom_issues = RestroomNoticeChecker.check_schedules( database, today )
      station_issues = StationClosureChecker.check_schedules( database, today )
      route_issues = ZoomobileRouteChecker.check_schedules( database, today )
      viewing_hour_issues = cls.check_viewing_hours( database, today )
      attraction_issues = cls.check_attractions( database, today )
      restaurant_issues = cls.check_restaurants( database, today )
      gift_shop_issues = cls.check_gift_shops( database, today )
      drinking_fountain_issues = SeasonalDrinkingFountainClosureChecker.check_schedules( database, today )
      attraction_list_issues = AttractionListChecker.check_lists( database, today )
      zoo_hours_issues = ZooHoursChecker.check_lists( database, today )
      event_issues = ZooEventChecker.check_schedules( database, today )
      issues = (
         exhibit_issues
         + encounter_issues
         + talk_issues
         + animal_issues
         + closure_update_issues
         + restroom_issues
         + station_issues
         + route_issues
         + viewing_hour_issues
         + attraction_issues
         + restaurant_issues
         + gift_shop_issues
         + drinking_fountain_issues
         + attraction_list_issues
         + zoo_hours_issues
         + event_issues
      )
      print( CheckReportParser.format_fixed_count( CheckReport.fixed_count ) )
      print()
      print( CheckReportParser.format_counts(
         exhibits=exhibit_issues,
         encounters=encounter_issues,
         talks=talk_issues,
         animals=animal_issues,
         closure_updates=closure_update_issues,
         restrooms=restroom_issues,
         stations=station_issues,
         routes=route_issues,
         viewing_hours=viewing_hour_issues,
         attractions=attraction_issues,
         restaurants=restaurant_issues,
         gift_shops=gift_shop_issues,
         drinking_fountains=drinking_fountain_issues,
         attraction_list=attraction_list_issues,
         zoo_hours=zoo_hours_issues,
         events=event_issues,
      ) )
      print()
      print( CheckReportParser.format_error_count( issues ) )

      if issues:
         return CheckExitCode.DIFFERENCES

      return CheckExitCode.CLEAR


   @classmethod
   def main( cls ) -> int:
      args = cls.parse_args()

      if not args.database.exists():
         raise RuntimeError( AppStringProvider.format( 'checks.couldNotFindDatabase' ) )

      return cls.run_checks_keeping_database_on_crash( args.database, DateValues.today() )


   @classmethod
   def run_checks_keeping_database_on_crash( cls, database: Path, today: date ) -> int:
      original = database.read_bytes()

      try:
         return cls.run_checks( database, today )
      except BaseException:
         database.write_bytes( original )
         raise


if __name__ == '__main__':
   raise SystemExit( ScheduleChecker.main() )
