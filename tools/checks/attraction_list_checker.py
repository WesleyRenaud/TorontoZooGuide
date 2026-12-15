from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .app_attraction_not_on_website_checker import AppAttractionNotOnWebsiteChecker
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .website_attraction_not_in_app_checker import WebsiteAttractionNotInAppChecker


class AttractionListChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.attractionList.description' )
      )


   @classmethod
   def check_lists( cls, database: Path, today: date ) -> int:
      return (
         WebsiteAttractionNotInAppChecker.check_lists( database, today )
         + AppAttractionNotOnWebsiteChecker.check_lists( database, today )
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_lists )


if __name__ == '__main__':
   raise SystemExit( AttractionListChecker.main() )
