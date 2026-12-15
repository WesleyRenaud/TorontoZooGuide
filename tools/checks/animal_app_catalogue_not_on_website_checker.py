from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from .animal_catalogue import AnimalCatalogue
from api.app_string_provider import AppStringProvider
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .check_report import CheckReport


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
   def check_lists( cls, database: Path, today: date ) -> int:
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
      app_only = AnimalCatalogue.missing_labels( unapproved_app_listings, website_listings )

      print( CheckReport.heading( 'animalList', today ) )
      print()
      CheckReport.print_category( 'checks.appCatalogueNotOnWebsite', app_only )
      return len( app_only )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_lists )


if __name__ == '__main__':
   raise SystemExit( AnimalAppCatalogueNotOnWebsiteChecker.main() )
