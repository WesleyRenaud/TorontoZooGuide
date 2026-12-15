from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .check_report import CheckReport
from .restaurant_catalogue import RestaurantCatalogue


class WebsiteRestaurantNotInAppChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.restaurantList.description' )
      )


   @classmethod
   def check_lists( cls, database: Path, today: date ) -> int:
      restaurants = RestaurantCatalogue.load_restaurants( database, today )
      cards = RestaurantCatalogue.fetch_website_restaurants()
      website_only = RestaurantCatalogue.website_only_lines( cards, restaurants )

      print( CheckReport.heading( 'restaurantList', today ) )
      print()
      CheckReport.print_category( 'checks.websiteOnly', website_only )
      return len( website_only )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_lists )


if __name__ == '__main__':
   raise SystemExit( WebsiteRestaurantNotInAppChecker.main() )
