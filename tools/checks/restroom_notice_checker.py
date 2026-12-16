from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from api.database_connection_provider import DatabaseConnectionProvider
from api.restrooms.data_access.restroom_provider import RestroomProvider
from api.restrooms.data_access.restroom_record import RestroomRecord
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .closure_notice_run import ClosureNoticeRun
from .restroom_change import RestroomChange
from .restroom_notice_plan import RestroomNoticePlan
from .restroom_notice_reader import RestroomNoticeReader
from tools.fix.restroom_notice_fixer import RestroomNoticeFixer
from .website_page import WebsitePage


class RestroomNoticeChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.restroom.description' )
      )


   @classmethod
   def records( cls, database: Path ) -> list[ RestroomRecord ]:
      connection = DatabaseConnectionProvider.open( str( database ) )

      try:
         return RestroomProvider.fetch_restroom_records( connection )
      finally:
         connection.close()


   @classmethod
   def plan( cls, database: Path, today: date ) -> RestroomNoticePlan:
      notices = RestroomNoticeReader.read(
         WebsitePage.fetch_text( WebsitePage.url( WebsitePage.ALERTS ) )
      )
      return RestroomNoticePlan.build( notices, cls.records( database ), today )


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      return ClosureNoticeRun.check(
         database,
         today,
         cls.plan,
         RestroomNoticeFixer.apply,
         lambda built: ClosureNoticeRun.lines(
            built.added,
            lambda change: change.restroom,
            RestroomChange.added_line,
         ),
         lambda built: ClosureNoticeRun.lines(
            built.ended,
            lambda change: change.restroom,
            RestroomChange.ended_line,
         ),
         lambda built: ClosureNoticeRun.lines(
            built.extended,
            lambda change: change.restroom,
            RestroomChange.extended_line,
         ),
         [
            'checks.setRestroomFrom',
            'checks.setRestroomAlertFrom',
            'checks.openedRestroom',
            'checks.removedRestroomAlert',
            'checks.extendedRestroomThrough',
            'checks.extendedRestroomAlertThrough',
         ],
         'restroom',
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( RestroomNoticeChecker.main() )
