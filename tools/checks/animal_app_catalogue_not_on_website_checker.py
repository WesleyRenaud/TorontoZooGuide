from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from .animal_catalogue import AnimalCatalogue
from api.app_string_provider import AppStringProvider
from .catalogue_list_run import CatalogueListRun
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain


class AnimalAppCatalogueNotOnWebsiteChecker():
   ALLOWED_APP_ONLY_ANIMALS = {
      ( 'Cheetah', 'Indo-Malaya Outdoor' ),
      ( 'Great Horned Owl', 'Americas Pavilion' ),
      ( 'Greater Kudu', 'African Rainforest Pavilion' ),
      ( "Grevy's Zebra", 'Canadian Domain' ),
      ( 'Marabou Stork', 'African Rainforest Pavilion' ),
      ( 'Ostrich', 'African Rainforest Pavilion' ),
      ( 'Southern Ground Hornbill', 'African Rainforest Pavilion' ),
      ( 'West Caucasian Tur', 'Indo-Malaya Outdoor' ),
      ( 'White-Headed Vulture', 'African Rainforest Pavilion' ),
   }


   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse( AppStringProvider.format( 'reports.animalList.description' ) )


   @classmethod
   def lines( cls, database: Path, _today: date ) -> list[ str ]:
      app_listings, website_listings = AnimalCatalogue.listings( database )
      allowed_keys = {
         AnimalCatalogue.listing_key( exhibit, species, False )
         for species, exhibit in cls.ALLOWED_APP_ONLY_ANIMALS
      }
      unapproved_app_listings = {
         key: listing
         for key, listing in app_listings.items()
         if key not in allowed_keys
      }
      return AnimalCatalogue.missing_labels( unapproved_app_listings, website_listings )


   @classmethod
   def check_lists( cls, database: Path, today: date ) -> int:
      return CatalogueListRun.check(
         database,
         today,
         cls.lines,
         'animalList',
         'checks.appCatalogueNotOnWebsite',
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_lists )


if __name__ == '__main__':
   raise SystemExit( AnimalAppCatalogueNotOnWebsiteChecker.main() )
