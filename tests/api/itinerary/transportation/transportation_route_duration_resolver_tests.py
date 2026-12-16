from __future__ import annotations

from datetime import date

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.transportation.transportation_day_loop import TransportationDayLoop
from api.itinerary.transportation.transportation_day_loop_fetcher import TransportationDayLoopFetcher
from api.itinerary.transportation.transportation_route_duration_resolver import TransportationRouteDurationResolver
from api.itinerary.transportation.transportation_route_leg_segment import TransportationRouteLegSegment
from api.shared.enums.transportation_name import TransportationName


VISIT_DATE = date( 2026, 6, 15 )
MAIN = TestPlaces.transportation.MAIN_ZOOMOBILE_STATION
CANADA = TestPlaces.transportation.CANADIAN_DOMAIN_ZOOMOBILE_STATION
AFRICA = TestPlaces.transportation.AFRICA_ZOOMOBILE_STATION

SUMMER_LOOP = TransportationDayLoop(
   transportation=TransportationName.ZOOMOBILE,
   route='summer',
   main_station=MAIN,
   legs=[
      TransportationRouteLegSegment( MAIN, CANADA, 20 ),
      TransportationRouteLegSegment( CANADA, AFRICA, 10 ),
      TransportationRouteLegSegment( AFRICA, MAIN, 45 ),
   ],
)


def Test_Minutes_TestSummerLoop_ExpectDurationSum(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      TransportationDayLoopFetcher,
      'fetch',
      lambda conn, *, transportation, target_date: SUMMER_LOOP )

   minutes = TransportationRouteDurationResolver.minutes(
      None,
      transportation=TransportationName.ZOOMOBILE,
      target_date=VISIT_DATE )

   assert minutes == SUMMER_LOOP.duration_minutes()


def Test_Minutes_TestMissingLoop_ExpectNone(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      TransportationDayLoopFetcher,
      'fetch',
      lambda conn, *, transportation, target_date: None )

   minutes = TransportationRouteDurationResolver.minutes(
      None,
      transportation=TransportationName.ZOOMOBILE,
      target_date=VISIT_DATE )

   assert minutes is None
