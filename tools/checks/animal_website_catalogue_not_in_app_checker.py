from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from .animal_catalogue import AnimalCatalogue
from api.app_string_provider import AppStringProvider
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .check_report import CheckReport


class AnimalWebsiteCatalogueNotInAppChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse( AppStringProvider.format( 'reports.animalList.description' ) )


   @classmethod
   def check_lists( cls, database: Path, today: date ) -> int:
      app_listings, website_listings = AnimalCatalogue.listings( database )
      website_only = AnimalCatalogue.missing_labels( website_listings, app_listings )

      print( CheckReport.heading( 'animalList', today ) )
      print()
      CheckReport.print_category( 'checks.websiteCatalogueNotInApp', website_only )
      return len( website_only )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_lists )


if __name__ == '__main__':
   raise SystemExit( AnimalWebsiteCatalogueNotInAppChecker.main() )
