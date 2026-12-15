from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .guardians_talk_in_app_not_on_website_checker import GuardiansTalkInAppNotOnWebsiteChecker
from .guardians_talk_on_website_not_in_app_checker import GuardiansTalkOnWebsiteNotInAppChecker
from .guardians_talk_window_checker import GuardiansTalkWindowChecker


class GuardiansTalkScheduleChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.guardiansTalk.description' )
      )


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      return (
         GuardiansTalkInAppNotOnWebsiteChecker.check_schedules( database, today )
         + GuardiansTalkOnWebsiteNotInAppChecker.check_schedules( database, today )
         + GuardiansTalkWindowChecker.check_schedules( database, today )
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( GuardiansTalkScheduleChecker.main() )
