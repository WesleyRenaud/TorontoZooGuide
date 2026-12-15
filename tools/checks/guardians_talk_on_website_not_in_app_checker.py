from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .check_report import CheckReport
from .guardians_talk_check import GuardiansTalkCheck
from .guardians_talk_comparison import GuardiansTalkComparison


class GuardiansTalkOnWebsiteNotInAppChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.guardiansTalk.description' )
      )


   @classmethod
   def lines( cls, prepared: GuardiansTalkCheck ) -> list[ str ]:
      identities = prepared.website.listings() - prepared.catalog

      return [
         GuardiansTalkComparison.talk_line(
            identity,
            GuardiansTalkComparison.linked_animal( identity, prepared.animals ),
         )
         for identity in sorted( identities, key=GuardiansTalkComparison.label )
      ]


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      prepared = GuardiansTalkComparison.prepare( database, today )
      lines = cls.lines( prepared )
      CheckReport.report_category(
         'guardiansTalk',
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
   raise SystemExit( GuardiansTalkOnWebsiteNotInAppChecker.main() )
