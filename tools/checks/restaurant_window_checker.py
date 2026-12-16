from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from api.database_connection_provider import DatabaseConnectionProvider
from api.request_connection_provider import RequestConnectionProvider
from api.restaurants.coordinators.restaurant_coordinator import RestaurantCoordinator
from api.restaurants.data_access.restaurant_provider import RestaurantProvider
from api.restaurants.data_access.restaurant_schedule_record import RestaurantScheduleRecord
from api.shared.peak_months import PeakMonths
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .opening_window_run import OpeningWindowRun
from .restaurant_catalogue import RestaurantCatalogue
from tools.fix.restaurant_window_fixer import RestaurantWindowFixer
from .website_attraction import WebsiteAttraction
from .website_page import WebsitePage


class RestaurantWindowChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.restaurantWindow.description' )
      )


   @classmethod
   def load_names( cls, database: Path ) -> list[ str ]:
      connection = DatabaseConnectionProvider.open( str( database ) )
      RequestConnectionProvider.set( connection )

      try:
         return RestaurantCoordinator.get_restaurant_names()
      finally:
         RequestConnectionProvider.clear()
         connection.close()


   @classmethod
   def load_schedules( cls, database: Path ) -> list[ RestaurantScheduleRecord ]:
      connection = DatabaseConnectionProvider.open( str( database ) )

      try:
         return RestaurantProvider.fetch_restaurant_schedule_records( connection )
      finally:
         connection.close()


   @classmethod
   def listed_names(
         cls,
         card: WebsiteAttraction,
         names: list[ str ] ) -> list[ str ]:
      folded = WebsitePage.normalize_name( card.title )
      return next(
         (
            [ name ]
            for name in names
            if WebsitePage.normalize_name( name ) == folded
         ),
         [],
      )


   @classmethod
   def load_months( cls, database: Path ) -> dict[ str, PeakMonths ]:
      connection = DatabaseConnectionProvider.open( str( database ) )

      try:
         return RestaurantProvider.fetch_peak_months( connection )
      finally:
         connection.close()


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      return OpeningWindowRun.check(
         database,
         today,
         cls.load_names,
         RestaurantCatalogue.fetch_website_restaurants,
         cls.listed_names,
         cls.load_schedules,
         cls.load_months,
         lambda card: card.status,
         'restaurant',
         RestaurantCatalogue.app_line,
         RestaurantWindowFixer.apply,
         'restaurantWindow',
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( RestaurantWindowChecker.main() )
