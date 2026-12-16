from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from api.database_connection_provider import DatabaseConnectionProvider
from api.models import Update
from api.request_connection_provider import RequestConnectionProvider
from api.updates.coordinators.update_coordinator import UpdateCoordinator
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .closure_notice_run import ClosureNoticeRun
from .closure_update import ClosureUpdate
from .closure_update_builder import ClosureUpdateBuilder
from .closure_update_plan import ClosureUpdatePlan
from tools.fix.closure_update_fixer import ClosureUpdateFixer
from .website_closure import WebsiteClosure
from .website_page import WebsitePage


class ClosureUpdateChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.closureUpdate.description' )
      )


   @classmethod
   def active_updates( cls, database: Path, today: date ) -> list[ Update ]:
      connection = DatabaseConnectionProvider.open( str( database ) )
      RequestConnectionProvider.set( connection )

      try:
         return UpdateCoordinator.get_active_updates( today )
      finally:
         RequestConnectionProvider.clear()
         connection.close()


   @classmethod
   def plan( cls, database: Path, today: date ) -> ClosureUpdatePlan:
      notices = WebsiteClosure.closures(
         WebsitePage.fetch_text( WebsitePage.url( WebsitePage.ALERTS ) )
      )
      return ClosureUpdateBuilder.build(
         notices,
         cls.active_updates( database, today ),
         today,
      )


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      return ClosureNoticeRun.check(
         database,
         today,
         cls.plan,
         ClosureUpdateFixer.apply,
         lambda built: ClosureNoticeRun.lines(
            built.added,
            lambda update: update.title,
            ClosureUpdate.added_line,
         ),
         lambda built: ClosureNoticeRun.lines(
            built.ended,
            lambda update: update.title,
            ClosureUpdate.ended_line,
         ),
         lambda built: (
            ClosureNoticeRun.lines(
               built.extended,
               lambda update: update.title,
               ClosureUpdate.extended_line,
            )
            + ClosureNoticeRun.lines(
               built.trimmed,
               lambda update: update.title,
               ClosureUpdate.trimmed_line,
            )
         ),
         [
            'checks.setUpdateFor',
            'checks.setUpdateFrom',
            'checks.endedUpdate',
            'checks.extendedUpdateThrough',
            'checks.trimmedUpdateThrough',
         ],
         'closureUpdate',
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( ClosureUpdateChecker.main() )
