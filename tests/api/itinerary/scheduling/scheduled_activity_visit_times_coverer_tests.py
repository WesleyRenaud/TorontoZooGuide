from __future__ import annotations

from datetime import time
import sqlite3

import pytest

from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.scheduling.scheduled_activity_visit_times_coverer import ScheduledActivityVisitTimesCoverer
from api.shared.date_values import DateValues

TIME_09_00 = DateValues.time_key_string( time( 9, 0 ) )
TIME_10_00 = DateValues.time_key_string( time( 10, 0 ) )
TIME_11_00 = DateValues.time_key_string( time( 11, 0 ) )
TIME_11_30 = DateValues.time_key_string( time( 11, 30 ) )
TIME_12_00_PM = DateValues.display_time_string( time( 12, 0 ) )
TIME_17_00 = DateValues.time_key_string( time( 17, 0 ) )
TIME_3_30_PM = DateValues.display_time_string( time( 15, 30 ) )
TIME_4_15_PM = DateValues.display_time_string( time( 16, 15 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )

def Test_ArrivalCoveringStarts_TestUnsetArrival_ExpectNone() -> None:
   starts = [ TIME_11_00, TIME_10_00 ]

   arrival = ScheduledActivityVisitTimesCoverer.arrival_covering_starts(
      None,
      starts )

   assert arrival is None


def Test_ArrivalCoveringStarts_TestEarlierExistingArrival_ExpectUnchanged() -> None:
   existing_arrival = TIME_09_00
   starts = [ TIME_10_00, TIME_11_00 ]

   arrival = ScheduledActivityVisitTimesCoverer.arrival_covering_starts(
      existing_arrival,
      starts )

   assert arrival == existing_arrival


def Test_ArrivalCoveringStarts_TestLaterExistingArrival_ExpectPulledEarlier() -> None:
   existing_arrival = TIME_11_00
   earlier_start = TIME_10_00

   arrival = ScheduledActivityVisitTimesCoverer.arrival_covering_starts(
      existing_arrival,
      [ earlier_start ] )

   assert arrival == earlier_start


def Test_ArrivalCoveringStarts_TestNoStarts_ExpectExistingArrival() -> None:
   existing_arrival = TIME_09_00

   arrival = ScheduledActivityVisitTimesCoverer.arrival_covering_starts(
      existing_arrival,
      [] )

   assert arrival == existing_arrival


def Test_DepartureCoveringEnds_TestUnsetDeparture_ExpectNone() -> None:
   ends = [ TIME_10_00, TIME_11_30 ]

   departure = ScheduledActivityVisitTimesCoverer.departure_covering_ends(
      None,
      ends )

   assert departure is None


def Test_DepartureCoveringEnds_TestLaterExistingDeparture_ExpectUnchanged() -> None:
   existing_departure = TIME_17_00
   ends = [ TIME_10_00, TIME_11_00 ]

   departure = ScheduledActivityVisitTimesCoverer.departure_covering_ends(
      existing_departure,
      ends )

   assert departure == existing_departure


def Test_DepartureCoveringEnds_TestEarlierExistingDeparture_ExpectPushedLater() -> None:
   existing_departure = TIME_11_00
   later_end = TIME_11_30

   departure = ScheduledActivityVisitTimesCoverer.departure_covering_ends(
      existing_departure,
      [ later_end ] )

   assert departure == later_end


def Test_DepartureCoveringEnds_TestNoEnds_ExpectExistingDeparture() -> None:
   existing_departure = TIME_17_00

   departure = ScheduledActivityVisitTimesCoverer.departure_covering_ends(
      existing_departure,
      [] )

   assert departure == existing_departure


def Test_EnsureArrivalCoversStart_TestEarlierStart_ExpectArrivalUpdated(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   conn = sqlite3.connect( ':memory:' )
   start_time = DateValues.display_time_string( time( 9, 0 ) )
   current_arrival_time = TIME_9_30_AM
   updated_times: list[ str ] = []

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_activity_visit_times_coverer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda connection, arrival_time: updated_times.append( arrival_time ) or True )

   updated = ScheduledActivityVisitTimesCoverer.ensure_arrival_covers_start(
      conn,
      start_time=start_time,
      current_arrival_time=current_arrival_time )

   assert updated
   assert updated_times == [ start_time ]


def Test_EnsureArrivalCoversStart_TestLaterStart_ExpectUnchanged(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   conn = sqlite3.connect( ':memory:' )
   start_time = DateValues.display_time_string( time( 10, 0 ) )
   current_arrival_time = TIME_9_30_AM

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_activity_visit_times_coverer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda connection, arrival_time: pytest.fail( 'arrival should not be updated' ) )

   updated = ScheduledActivityVisitTimesCoverer.ensure_arrival_covers_start(
      conn,
      start_time=start_time,
      current_arrival_time=current_arrival_time )

   assert not updated


def Test_EnsureDepartureCoversEnd_TestLaterEnd_ExpectDepartureUpdated(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   conn = sqlite3.connect( ':memory:' )
   end_time = DateValues.display_time_string( time( 16, 10 ) )
   current_departure_time = TIME_12_00_PM
   updated_times: list[ str ] = []

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_activity_visit_times_coverer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda connection, departure_time: updated_times.append( departure_time ) or True )

   updated = ScheduledActivityVisitTimesCoverer.ensure_departure_covers_end(
      conn,
      end_time=end_time,
      current_departure_time=current_departure_time )

   assert updated
   assert updated_times == [ end_time ]


def Test_EnsureDepartureCoversEnd_TestEarlierEnd_ExpectUnchanged(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   conn = sqlite3.connect( ':memory:' )
   end_time = DateValues.display_time_string( time( 11, 0 ) )
   current_departure_time = TIME_12_00_PM

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_activity_visit_times_coverer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda connection, departure_time: pytest.fail( 'departure should not be updated' ) )

   updated = ScheduledActivityVisitTimesCoverer.ensure_departure_covers_end(
      conn,
      end_time=end_time,
      current_departure_time=current_departure_time )

   assert not updated


def Test_CoverForActivity_TestScheduledActivity_ExpectEnsureAndSeed(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   conn = sqlite3.connect( ':memory:' )
   start_time = TIME_3_30_PM
   end_time = TIME_4_15_PM
   current_arrival_time = TIME_9_30_AM
   current_departure_time = TIME_12_00_PM
   calls: list[ str ] = []

   monkeypatch.setattr(
      ScheduledActivityVisitTimesCoverer,
      'ensure_arrival_covers_start',
      lambda *args, **kwargs: calls.append( 'arrival' ) or False )
   monkeypatch.setattr(
      ScheduledActivityVisitTimesCoverer,
      'ensure_departure_covers_end',
      lambda *args, **kwargs: calls.append( 'departure' ) or False )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_activity_visit_times_coverer.ScheduledEndpointVisitTimesSyncer.seed_if_complete',
      lambda conn, itinerary: calls.append( 'seed' ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_activity_visit_times_coverer.ItineraryBuilder.build_current',
      lambda saved_itinerary, **context: ItineraryBuilder.empty() )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_activity_visit_times_coverer.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: type( 'SavedItinerary', (), {} )() )

   ScheduledActivityVisitTimesCoverer.cover_for_activity(
      conn,
      start_time=start_time,
      end_time=end_time,
      current_arrival_time=current_arrival_time,
      current_departure_time=current_departure_time,
      itinerary_context={} )

   assert calls == [ 'arrival', 'departure', 'seed' ]


def Test_CoverForActivity_TestSeedDisabled_ExpectEnsureOnly(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   conn = sqlite3.connect( ':memory:' )
   start_time = TIME_3_30_PM
   end_time = TIME_4_15_PM
   current_arrival_time = TIME_9_30_AM
   current_departure_time = TIME_12_00_PM
   calls: list[ str ] = []

   monkeypatch.setattr(
      ScheduledActivityVisitTimesCoverer,
      'ensure_arrival_covers_start',
      lambda *args, **kwargs: calls.append( 'arrival' ) or False )
   monkeypatch.setattr(
      ScheduledActivityVisitTimesCoverer,
      'ensure_departure_covers_end',
      lambda *args, **kwargs: calls.append( 'departure' ) or False )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_activity_visit_times_coverer.ScheduledEndpointVisitTimesSyncer.seed_if_complete',
      lambda conn, itinerary: calls.append( 'seed' ) )

   ScheduledActivityVisitTimesCoverer.cover_for_activity(
      conn,
      start_time=start_time,
      end_time=end_time,
      current_arrival_time=current_arrival_time,
      current_departure_time=current_departure_time,
      itinerary_context={},
      seed_if_complete=False )

   assert calls == [ 'arrival', 'departure' ]
