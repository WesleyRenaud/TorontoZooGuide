from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from api.restaurants.data_access.restaurant_provider import RestaurantProvider
from api.shared.enums.item_type import ItemType
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .restaurant_detail_image import RestaurantDetailImage
from .temporary_closure_run import TemporaryClosureRun
from tools.fix.restaurant_temporary_closure_fixer import RestaurantTemporaryClosureFixer


class RestaurantTemporaryClosureChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.temporaryRestaurant.description' )
      )


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      return TemporaryClosureRun.check(
         database,
         today,
         RestaurantProvider.fetch_restaurant_names,
         RestaurantProvider.fetch_restaurant_schedule_override_records,
         'restaurant',
         ItemType.RESTAURANT,
         RestaurantDetailImage.source,
         RestaurantTemporaryClosureFixer.apply,
         'temporaryRestaurant',
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( RestaurantTemporaryClosureChecker.main() )
