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
from tools.fix.guardians_talk_in_app_not_on_website_fixer import GuardiansTalkInAppNotOnWebsiteFixer


class GuardiansTalkInAppNotOnWebsiteChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.guardiansTalk.description' )
      )


   @classmethod
   def lines( cls, database: Path, prepared: GuardiansTalkCheck ) -> list[ str ]:
      website_talks = {
         ( listing.name, listing.location )
         for listing in prepared.website.listings()
      }
      identities = {
         listing
         for listing in prepared.app.listings()
         if ( listing.name, listing.location ) not in website_talks
      }

      return [
         GuardiansTalkComparison.talk_line(
            identity,
            GuardiansTalkComparison.linked_animal( identity, prepared.animals ),
            [
               GuardiansTalkInAppNotOnWebsiteFixer.fix(
                  database,
                  identity.name,
                  identity.location,
               ),
            ],
         )
         for identity in sorted( identities, key=GuardiansTalkComparison.label )
      ]


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      prepared = GuardiansTalkComparison.prepare( database, today )
      lines = cls.lines( database, prepared )
      CheckReport.report_category(
         'guardiansTalk',
         today,
         prepared.note,
         'checks.scheduledInAppOnly',
         lines,
      )
      phrase = CheckReport.text( 'checks.removedSchedule' )
      return sum( phrase not in line for line in lines )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( GuardiansTalkInAppNotOnWebsiteChecker.main() )
