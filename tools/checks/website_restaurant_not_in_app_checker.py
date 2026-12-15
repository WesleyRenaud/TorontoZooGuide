from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .catalogue_list_run import CatalogueListRun
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .restaurant_catalogue import RestaurantCatalogue


class WebsiteRestaurantNotInAppChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.restaurantList.description' )
      )


   @staticmethod
   def lines( database: Path, today: date ) -> list[ str ]:
      restaurants = RestaurantCatalogue.load_restaurants( database, today )
      cards = RestaurantCatalogue.fetch_website_restaurants()
      return RestaurantCatalogue.website_only_lines( cards, restaurants )


   @classmethod
   def check_lists( cls, database: Path, today: date ) -> int:
      return CatalogueListRun.check(
         database,
         today,
         cls.lines,
         'restaurantList',
         'checks.websiteOnly',
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_lists )


if __name__ == '__main__':
   raise SystemExit( WebsiteRestaurantNotInAppChecker.main() )
