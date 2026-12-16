from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from .animal_catalogue import AnimalCatalogue
from api.app_string_provider import AppStringProvider
from .catalogue_list_run import CatalogueListRun
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain


class AnimalWebsiteCatalogueNotInAppChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse( AppStringProvider.format( 'reports.animalList.description' ) )


   @staticmethod
   def lines( database: Path, _today: date ) -> list[ str ]:
      app_listings, website_listings = AnimalCatalogue.listings( database )
      return AnimalCatalogue.missing_labels( website_listings, app_listings )


   @classmethod
   def check_lists( cls, database: Path, today: date ) -> int:
      return CatalogueListRun.check(
         database,
         today,
         cls.lines,
         'animalList',
         'checks.websiteCatalogueNotInApp',
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_lists )


if __name__ == '__main__':
   raise SystemExit( AnimalWebsiteCatalogueNotInAppChecker.main() )
