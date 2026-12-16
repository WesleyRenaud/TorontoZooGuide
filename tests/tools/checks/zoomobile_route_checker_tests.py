from __future__ import annotations

from datetime import date
from pathlib import Path
import sqlite3
from typing import NamedTuple

from api_test_support.test_places import TestPlaces
import pytest

from api.shared.date_values import DateValues
from tools.checks.check_report import CheckReport
from tools.checks.zoomobile_route import ZoomobileRoute
from tools.checks.zoomobile_route_checker import ZoomobileRouteChecker
from tools.checks.zoomobile_route_reader import ZoomobileRouteReader

DATE_2026_11_01 = DateValues.date_key_string( date( 2026, 11, 1 ) )
DATE_2026_11_08 = DateValues.date_key_string( date( 2026, 11, 8 ) )
DATE_2026_11_14 = DateValues.date_key_string( date( 2026, 11, 14 ) )
DATE_2026_11_28 = DateValues.date_key_string( date( 2026, 11, 28 ) )
DATE_2027_04_30 = DateValues.date_key_string( date( 2027, 4, 30 ) )

class RouteSchedule( NamedTuple ):
   route: str
   start_date: str
   end_date: str | None


TODAY = date( 2026, 11, 14 )
SCHEMA = """
CREATE TABLE TransportationRoute (
   TRANSPORTATION TEXT NOT NULL,
   ROUTE TEXT NOT NULL,
   PRIMARY KEY (TRANSPORTATION, ROUTE)
);

CREATE TABLE TransportationRouteSchedule (
   TRANSPORTATION TEXT NOT NULL,
   SCHEDULE_START_DATE TEXT NOT NULL,
   SCHEDULE_END_DATE TEXT,
   ROUTE TEXT NOT NULL,
   PRIMARY KEY (TRANSPORTATION, SCHEDULE_START_DATE)
);
"""


def database( path: Path ) -> None:
   connection = sqlite3.connect( path )
   connection.executescript( SCHEMA )
   connection.executemany(
      'INSERT INTO TransportationRoute ( TRANSPORTATION, ROUTE ) VALUES ( ?, ? )',
      [ ( TestPlaces.transportation.ZOOMMOBILE, 'summer' ), ( TestPlaces.transportation.ZOOMMOBILE, 'winter' ) ],
   )
   connection.commit()
   connection.close()


def insert_route( path: Path, route: str, start: str, end: str ) -> None:
   connection = sqlite3.connect( path )
   connection.execute(
      """   INSERT INTO TransportationRouteSchedule (
               TRANSPORTATION, SCHEDULE_START_DATE, SCHEDULE_END_DATE, ROUTE
            ) VALUES ( 'Zoomobile', ?, ?, ? )
      """,
      ( start, end, route ),
   )
   connection.commit()
   connection.close()


def rows( path: Path ) -> list[ RouteSchedule ]:
   connection = sqlite3.connect( path )
   loaded = list( connection.execute(
      """   SELECT ROUTE, SCHEDULE_START_DATE, SCHEDULE_END_DATE
            FROM TransportationRouteSchedule
            ORDER BY SCHEDULE_START_DATE
      """
   ) )
   connection.close()
   return [ RouteSchedule( *row ) for row in loaded ]


def Test_CheckSchedules_TestSummerInNovember_ExpectTwoWeeks(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   monkeypatch.setattr(
      ZoomobileRouteReader,
      'read',
      lambda: ZoomobileRoute( 'summer' ),
   )
   CheckReport.reset_fixed_count()

   result = ZoomobileRouteChecker.check_schedules( database_path, TODAY )
   output = capsys.readouterr().out

   assert result == 0
   assert rows( database_path ) == [ RouteSchedule( 'summer', DATE_2026_11_14, DATE_2026_11_28 ) ]
   assert f'Set the route to Summer until { DateValues.display_date_string( date( 2026, 11, 28 ) ) }.' in output


def Test_CheckSchedules_TestLongerSummer_ExpectTrimmed(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_route( database_path, 'summer', DATE_2026_11_01, DateValues.date_key_string( date( 2026, 12, 31 ) ) )
   monkeypatch.setattr(
      ZoomobileRouteReader,
      'read',
      lambda: ZoomobileRoute( 'summer' ),
   )
   CheckReport.reset_fixed_count()

   ZoomobileRouteChecker.check_schedules( database_path, TODAY )

   assert rows( database_path ) == [ RouteSchedule( 'summer', DATE_2026_11_01, DATE_2026_11_28 ) ]


def Test_CheckSchedules_TestWinterStored_ExpectSummerFromToday(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_route( database_path, 'winter', DATE_2026_11_08, DATE_2027_04_30 )
   monkeypatch.setattr(
      ZoomobileRouteReader,
      'read',
      lambda: ZoomobileRoute( 'summer' ),
   )
   CheckReport.reset_fixed_count()

   ZoomobileRouteChecker.check_schedules( database_path, TODAY )

   assert rows( database_path ) == [
      RouteSchedule( 'winter', DATE_2026_11_08, DateValues.date_key_string( date( 2026, 11, 13 ) ) ),
      RouteSchedule( 'summer', DATE_2026_11_14, DATE_2026_11_28 ),
   ]


def Test_CheckSchedules_TestAprilSummer_ExpectFullSummer(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_route( database_path, 'winter', DATE_2026_11_01, DATE_2027_04_30 )
   monkeypatch.setattr(
      ZoomobileRouteReader,
      'read',
      lambda: ZoomobileRoute( 'summer' ),
   )
   CheckReport.reset_fixed_count()

   ZoomobileRouteChecker.check_schedules( database_path, date( 2027, 4, 15 ) )

   assert rows( database_path ) == [
      RouteSchedule( 'winter', DATE_2026_11_01, DateValues.date_key_string( date( 2027, 4, 14 ) ) ),
      RouteSchedule( 'summer', DateValues.date_key_string( date( 2027, 4, 15 ) ), DateValues.date_key_string( date( 2027, 10, 31 ) ) ),
   ]
