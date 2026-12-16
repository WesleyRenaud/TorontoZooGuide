from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.scheduling.bulk.bulk_schedule_finalize_builder import BulkScheduleFinalizeBuilder
from api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer import ScheduledEndpointVisitTimesSyncer
from api.models import Animal
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType, Position
from api.shared.enums import ItinerarySaveIssueItemType

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICAN_PENGUIN = TestPlaces.animals.AFRICAN_PENGUIN
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
DATE_2026_06_20 = DateValues.date_key_string( date( 2026, 6, 20 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )
TIME_9_38_AM = DateValues.display_time_string( time( 9, 38 ) )

CHEETAH = ItineraryAnimalRecord(
   species=TestPlaces.animals.CHEETAH,
   exhibit='Indo-Malaya',
   old_likelihood=None,
   new_likelihood=100,
   start_time=TIME_9_30_AM,
   end_time=TIME_9_38_AM,
)
PENGUIN = ItineraryAnimalRecord(
   species=AFRICAN_PENGUIN,
   exhibit=AFRICA_SAVANNA,
   enclosure_name=TestPlaces.enclosures.OUTDOOR,
   old_likelihood=None,
   new_likelihood=100,
)
LION = ItineraryAnimalRecord(
   species=AFRICAN_LION,
   exhibit=AFRICA_SAVANNA,
   old_likelihood=None,
   new_likelihood=100,
)

PARTIAL_SAVED_ITINERARY = SavedItinerary(
   date_value=DATE_2026_06_20,
   arrival_time=None,
   departure_time=None,
   animal_rows=[
      CHEETAH,
      ItineraryAnimalRecord(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         old_likelihood=None,
         new_likelihood=100,
      ),
      ItineraryAnimalRecord(
         species=AFRICAN_PENGUIN,
         exhibit=AFRICA_SAVANNA,
         enclosure_name=TestPlaces.enclosures.OUTDOOR,
         old_likelihood=None,
         new_likelihood=100,
      ),
   ],
)

FULLY_SCHEDULED_PREVIOUS_ITINERARY = ItineraryBuilder.build(
   date=DATE_2026_06_20,
   selected_exhibits=[],
   animals=[
      Animal(
         species=TestPlaces.animals.CHEETAH,
         exhibit='Indo-Malaya',
         start_time=TIME_9_30_AM,
         end_time=TIME_9_38_AM ),
      Animal(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         start_time=DateValues.display_time_string( time( 9, 40 ) ),
         end_time=DateValues.display_time_string( time( 9, 48 ) ) ),
      Animal(
         species=AFRICAN_PENGUIN,
         exhibit=AFRICA_SAVANNA,
         enclosure_name=TestPlaces.enclosures.OUTDOOR,
         start_time=DateValues.display_time_string( time( 9, 50 ) ),
         end_time=DateValues.display_time_string( time( 10, 5 ) ) ),
   ],
   attractions=[],
   transportations=[],
   transportation_stations=[],
   guardians_talks=[],
   wild_encounters=[],
   events=[],
   arrival_time=DateValues.display_time_string( time( 9, 20 ) ),
   departure_time=DateValues.display_time_string( time( 10, 15 ) ) )

PARTIAL_CURRENT_ITINERARY = ItineraryBuilder.build(
   date=DATE_2026_06_20,
   selected_exhibits=[],
   animals=[
      Animal(
         species=TestPlaces.animals.CHEETAH,
         exhibit='Indo-Malaya',
         start_time=TIME_9_30_AM,
         end_time=TIME_9_38_AM ),
      Animal(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA ),
      Animal(
         species=AFRICAN_PENGUIN,
         exhibit=AFRICA_SAVANNA,
         enclosure_name=TestPlaces.enclosures.OUTDOOR ),
   ],
   attractions=[],
   transportations=[],
   transportation_stations=[],
   guardians_talks=[],
   wild_encounters=[],
   events=[],
   arrival_time=None,
   departure_time=None )

ITINERARY_CONTEXT = { 'visit_date_temp': None }


@pytest.fixture
def finalize_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   yield conn
   conn.close()


def Test_Finalize_TestRemainingStops_ExpectNotEnoughTimeIssue(
      finalize_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_finalize_builder.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: PARTIAL_SAVED_ITINERARY )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_finalize_builder.ItineraryBuilder.build_current',
      lambda saved_itinerary, **context: PARTIAL_CURRENT_ITINERARY )
   monkeypatch.setattr(
      ScheduledEndpointVisitTimesSyncer,
      'sync_if_complete',
      lambda conn, itinerary: None )
   monkeypatch.setattr(
      ScheduledEndpointVisitTimesSyncer,
      'clear_if_became_incomplete',
      lambda conn, **kwargs: None )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_finalize_builder.ItinerarySaveResultBuilder.persist_walk_route',
      lambda conn, **context: None )

   result = BulkScheduleFinalizeBuilder.finalize(
      finalize_conn,
      previous_itinerary=FULLY_SCHEDULED_PREVIOUS_ITINERARY,
      itinerary_context=ITINERARY_CONTEXT,
      remaining_stops=[ PENGUIN, LION ] )

   assert result.status == ItineraryErrorType.SUCCESS
   assert len( result.reasons ) == 1
   assert (
      result.reasons[ Position.FIRST ].code
      == ItineraryErrorType.BULK_SCHEDULE_ITINERARY_NOT_ENOUGH_TIME )
   assert [ item.name for item in result.reasons[ Position.FIRST ].items ] == [
      PENGUIN.species,
      LION.species,
   ]
   assert [ item.location for item in result.reasons[ Position.FIRST ].items ] == [
      PENGUIN.exhibit,
      LION.exhibit,
   ]
   assert result.reasons[ Position.FIRST ].items[ Position.FIRST ].item_type == ItinerarySaveIssueItemType.ANIMAL
   assert {
      animal.species
      for animal in result.itinerary.animals
      if animal.start_time is not None and animal.end_time is not None
   } == { CHEETAH.species }


def Test_Finalize_TestRemainingStops_ExpectVisitTimesClearedWhenIncomplete(
      finalize_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   calls: list[ str ] = []

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_finalize_builder.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: PARTIAL_SAVED_ITINERARY )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_finalize_builder.ItineraryBuilder.build_current',
      lambda saved_itinerary, **context: PARTIAL_CURRENT_ITINERARY )
   monkeypatch.setattr(
      ScheduledEndpointVisitTimesSyncer,
      'sync_if_complete',
      lambda conn, itinerary: calls.append( 'sync' ) )
   monkeypatch.setattr(
      ScheduledEndpointVisitTimesSyncer,
      'clear_if_became_incomplete',
      lambda conn, **kwargs: calls.append( 'clear' ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_finalize_builder.ItinerarySaveResultBuilder.persist_walk_route',
      lambda conn, **context: None )

   result = BulkScheduleFinalizeBuilder.finalize(
      finalize_conn,
      previous_itinerary=FULLY_SCHEDULED_PREVIOUS_ITINERARY,
      itinerary_context=ITINERARY_CONTEXT,
      remaining_stops=[ PENGUIN, LION ] )

   assert result.status == ItineraryErrorType.SUCCESS
   assert calls == [ 'sync', 'clear' ]
   assert result.itinerary.arrival_time is None
   assert result.itinerary.departure_time is None
   assert any(
      animal.start_time is not None
      for animal in result.itinerary.animals )


def Test_Finalize_TestNoRemainingStops_ExpectNoIssue(
      finalize_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_finalize_builder.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: PARTIAL_SAVED_ITINERARY )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_finalize_builder.ItineraryBuilder.build_current',
      lambda saved_itinerary, **context: FULLY_SCHEDULED_PREVIOUS_ITINERARY )
   monkeypatch.setattr(
      ScheduledEndpointVisitTimesSyncer,
      'sync_if_complete',
      lambda conn, itinerary: None )
   monkeypatch.setattr(
      ScheduledEndpointVisitTimesSyncer,
      'clear_if_became_incomplete',
      lambda conn, **kwargs: None )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_finalize_builder.ItinerarySaveResultBuilder.persist_walk_route',
      lambda conn, **context: None )

   result = BulkScheduleFinalizeBuilder.finalize(
      finalize_conn,
      previous_itinerary=FULLY_SCHEDULED_PREVIOUS_ITINERARY,
      itinerary_context=ITINERARY_CONTEXT )

   assert result.status == ItineraryErrorType.SUCCESS
   assert result.reasons == []
