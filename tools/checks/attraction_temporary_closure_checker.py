from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from api.attractions.data_access.attraction_provider import AttractionProvider
from api.shared.enums.item_type import ItemType
from .attraction_detail_image import AttractionDetailImage
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .temporary_closure_run import TemporaryClosureRun
from tools.fix.attraction_temporary_closure_fixer import AttractionTemporaryClosureFixer


class AttractionTemporaryClosureChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.temporaryAttraction.description' )
      )


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      return TemporaryClosureRun.check(
         database,
         today,
         AttractionProvider.fetch_attraction_names,
         AttractionProvider.fetch_attraction_schedule_override_records,
         'attraction',
         ItemType.ATTRACTION,
         AttractionDetailImage.source,
         AttractionTemporaryClosureFixer.apply,
         'temporaryAttraction',
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( AttractionTemporaryClosureChecker.main() )
