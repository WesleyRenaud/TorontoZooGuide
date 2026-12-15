from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .check_report import CheckReport
from .wild_encounter_check import WildEncounterCheck
from .wild_encounter_comparison import WildEncounterComparison


class WildEncounterOnWebsiteNotInAppChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.wildEncounter.description' )
      )


   @classmethod
   def lines( cls, prepared: WildEncounterCheck ) -> list[ str ]:
      catalog = { encounter.name for encounter in prepared.encounters }
      names = prepared.website_names - catalog

      return [
         WildEncounterComparison.website_only_line( name, prepared.images.for_name( name ) )
         for name in sorted( names, key=str.casefold )
      ]


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      prepared = WildEncounterComparison.prepare( database, today )
      lines = cls.lines( prepared )
      CheckReport.report_category(
         'wildEncounter',
         today,
         prepared.note,
         'checks.scheduledOnWebsiteOnly',
         lines,
      )
      return len( lines )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( WildEncounterOnWebsiteNotInAppChecker.main() )
