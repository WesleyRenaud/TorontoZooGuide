from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.animals.coordinators.animal_coordinator import AnimalCoordinator
from api.animals.domain.temporary_off_display_animal import TemporaryOffDisplayAnimal
from api.app_string_provider import AppStringProvider
from api.database_connection_provider import DatabaseConnectionProvider
from api.request_connection_provider import RequestConnectionProvider
from api.shared.calendar_dates import CalendarDates
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .check_report import CheckReport
from .season_window import SeasonWindow
from tools.fix.animal_temporary_off_display_extension_fixer import AnimalTemporaryOffDisplayExtensionFixer
from .website_temporarily_off_display_animal import WebsiteTemporarilyOffDisplayAnimal


class AnimalTemporaryOffDisplayExtensionChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.temporaryOffDisplay.description' )
      )


   @classmethod
   def load_animals( cls, database: Path ) -> list[ TemporaryOffDisplayAnimal ]:
      connection = DatabaseConnectionProvider.open( str( database ) )
      RequestConnectionProvider.set( connection )

      try:
         return AnimalCoordinator.get_temporary_off_display_extension_animals()
      finally:
         RequestConnectionProvider.clear()
         connection.close()


   @classmethod
   def ending_within_the_week(
         cls,
         database: Path,
         today: date ) -> list[ TemporaryOffDisplayAnimal ]:
      return [
         animal
         for animal in cls.load_animals( database )
         if SeasonWindow.needs_week_extension(
            animal.covers( today ),
            animal.end,
            today,
         )
      ]


   @classmethod
   def still_listed(
         cls,
         animals: list[ TemporaryOffDisplayAnimal ] ) -> list[ TemporaryOffDisplayAnimal ]:
      listings = WebsiteTemporarilyOffDisplayAnimal.fetch()
      return [
         animal
         for animal in animals
         if WebsiteTemporarilyOffDisplayAnimal.lists_enclosure( listings, animal.enclosure() )
      ]


   @classmethod
   def category_lines( cls, database: Path, today: date ) -> list[ str ] | None:
      animals = cls.ending_within_the_week( database, today )

      if animals == []:
         return None

      listed = cls.still_listed( animals )

      if listed == []:
         return None

      return AnimalTemporaryOffDisplayExtensionFixer.fix(
         database,
         listed,
         CalendarDates.one_week_later( today ),
      )


   @classmethod
   def report( cls, lines: list[ str ] ) -> None:
      CheckReport.print_category( 'checks.temporaryOffDisplayOnWebsiteAndInApp', lines )


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      lines = cls.category_lines( database, today )

      if lines is None:
         return 0

      print( CheckReport.heading( 'temporaryOffDisplay', today ) )
      print()
      cls.report( lines )
      corrected = CheckReport.text( 'checks.extendedOffDisplayThrough' )
      return sum( corrected not in line for line in lines )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( AnimalTemporaryOffDisplayExtensionChecker.main() )
