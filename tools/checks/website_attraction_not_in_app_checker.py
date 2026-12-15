from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .attraction_catalogue import AttractionCatalogue
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .check_report import CheckReport


class WebsiteAttractionNotInAppChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.attractionList.description' )
      )


   @classmethod
   def check_lists( cls, database: Path, today: date ) -> int:
      app_listings = AttractionCatalogue.app_listings(
         AttractionCatalogue.load_attractions( database )
      )
      website_listings = AttractionCatalogue.website_listings(
         AttractionCatalogue.fetch_website_attractions()
      )
      website_only = [
         AttractionCatalogue.website_line( listing )
         for listing in AttractionCatalogue.missing_listings( website_listings, app_listings )
      ]

      print( CheckReport.heading( 'attractionList', today ) )
      print()
      CheckReport.print_category( 'checks.websiteOnly', website_only )
      return len( website_only )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_lists )


if __name__ == '__main__':
   raise SystemExit( WebsiteAttractionNotInAppChecker.main() )
