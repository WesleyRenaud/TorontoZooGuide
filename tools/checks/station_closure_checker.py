from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from api.database_connection_provider import DatabaseConnectionProvider
from api.shared.enums.transportation_name import TransportationName
from api.transportation.data_access.transportation_station_status_provider import TransportationStationStatusProvider
from api.transportation.data_access.transportation_station_status_record import TransportationStationStatusRecord
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .closure_notice_run import ClosureNoticeRun
from .station_change import StationChange
from .station_closure_plan import StationClosurePlan
from .station_closure_reader import StationClosureReader
from tools.fix.station_closure_fixer import StationClosureFixer
from .website_page import WebsitePage


class StationClosureChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.stationClosure.description' )
      )


   @classmethod
   def records( cls, database: Path ) -> list[ TransportationStationStatusRecord ]:
      connection = DatabaseConnectionProvider.open( str( database ) )

      try:
         return TransportationStationStatusProvider.fetch_transportation_station_status_records(
            connection,
            TransportationName.ZOOMOBILE.value,
         )
      finally:
         connection.close()


   @classmethod
   def plan( cls, database: Path, today: date ) -> StationClosurePlan:
      notices = StationClosureReader.read(
         WebsitePage.fetch_text( WebsitePage.url( WebsitePage.ALERTS ) ),
         today,
      )
      return StationClosurePlan.build( notices, cls.records( database ), today )


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      return ClosureNoticeRun.check(
         database,
         today,
         cls.plan,
         StationClosureFixer.apply,
         lambda built: ClosureNoticeRun.lines(
            built.added,
            lambda change: change.station,
            StationChange.added_line,
         ),
         lambda built: ClosureNoticeRun.lines(
            built.ended,
            lambda change: change.station,
            StationChange.ended_line,
         ),
         lambda built: ClosureNoticeRun.lines(
            built.extended,
            lambda change: change.station,
            StationChange.extended_line,
         ),
         [
            'checks.setStationFrom',
            'checks.openedStation',
            'checks.extendedStationThrough',
         ],
         'stationClosure',
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( StationClosureChecker.main() )
