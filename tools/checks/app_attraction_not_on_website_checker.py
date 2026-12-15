from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .attraction_catalogue import AttractionCatalogue
from .catalogue_list_run import CatalogueListRun
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain


class AppAttractionNotOnWebsiteChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.attractionList.description' )
      )


   @staticmethod
   def lines( database: Path, _today: date ) -> list[ str ]:
      app_listings = AttractionCatalogue.app_listings(
         AttractionCatalogue.load_attractions( database )
      )
      website_listings = AttractionCatalogue.website_listings(
         AttractionCatalogue.fetch_website_attractions()
      )
      return [
         AttractionCatalogue.app_line( name )
         for name in AttractionCatalogue.missing_names( app_listings, website_listings )
      ]


   @classmethod
   def check_lists( cls, database: Path, today: date ) -> int:
      return CatalogueListRun.check(
         database,
         today,
         cls.lines,
         'attractionList',
         'checks.appOnly',
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_lists )


if __name__ == '__main__':
   raise SystemExit( AppAttractionNotOnWebsiteChecker.main() )
