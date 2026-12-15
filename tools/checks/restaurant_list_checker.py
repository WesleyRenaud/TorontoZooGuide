from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .app_restaurant_not_on_website_checker import AppRestaurantNotOnWebsiteChecker
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .restaurant_catalogue import RestaurantCatalogue
from .website_restaurant_not_in_app_checker import WebsiteRestaurantNotInAppChecker


class RestaurantListChecker():
   ALLOWED_WEBSITE_ONLY_RESTAURANTS = RestaurantCatalogue.ALLOWED_WEBSITE_ONLY_RESTAURANTS


   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.restaurantList.description' )
      )


   @classmethod
   def check_lists( cls, database: Path, today: date ) -> int:
      return (
         WebsiteRestaurantNotInAppChecker.check_lists( database, today )
         + AppRestaurantNotOnWebsiteChecker.check_lists( database, today )
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_lists )


if __name__ == '__main__':
   raise SystemExit( RestaurantListChecker.main() )
