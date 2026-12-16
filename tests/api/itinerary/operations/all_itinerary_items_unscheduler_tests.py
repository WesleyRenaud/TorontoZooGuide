from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.animals.coordinators.animal_coordinator import AnimalCoordinator
from api.attractions.coordinators.attraction_coordinator import AttractionCoordinator
from api.guardians.coordinators.guardians_coordinator import GuardiansCoordinator
from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_attraction_record import ItineraryAttractionRecord
from api.itinerary.data_access.itinerary_event_record import ItineraryEventRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.operations.all_itinerary_items_unscheduler import AllItineraryItemsUnscheduler
from api.itinerary.results.itinerary_save_result import ItinerarySaveResult
from api.itinerary.scheduling.items.itinerary_save_result_builder import ItinerarySaveResultBuilder
from api.models import Animal, Attraction
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType, ItineraryEventType, Position
from api.wild_encounters.coordinators.wild_encounter_coordinator import WildEncounterCoordinator

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
DATE_2026_06_15 = DateValues.date_key_string( date( 2026, 6, 15 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )

CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL
ITINERARY_CONTEXT = { 'visit_date_temp': 20.0 }

SCHEDULED_SAVED_ITINERARY = SavedItinerary(
   date_value=DATE_2026_06_15,
   arrival_time=TIME_9_30_AM,
   departure_time=TIME_5_00_PM,
   animal_rows=[
      ItineraryAnimalRecord(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         start_time=DateValues.display_time_string( time( 10, 0 ) ),
         end_time=DateValues.display_time_string( time( 10, 8 ) ),
      ),
   ],
   attraction_rows=[
      ItineraryAttractionRecord(
         attraction=CAROUSEL,
         old_likelihood=None,
         new_likelihood=None,
         start_time=DateValues.display_time_string( time( 11, 0 ) ),
         end_time=DateValues.display_time_string( time( 11, 20 ) ),
      ),
   ],
   event_rows=[
      ItineraryEventRecord(
         event_type=ItineraryEventType.LUNCH,
         start_time=DateValues.display_time_string( time( 12, 0 ) ),
         end_time=DateValues.display_time_string( time( 12, 30 ) ),
      ),
   ],
)

UNSCHEDULED_SAVED_ITINERARY = SavedItinerary(
   date_value=DATE_2026_06_15,
   arrival_time=TIME_9_30_AM,
   departure_time=TIME_5_00_PM,
   animal_rows=[
      ItineraryAnimalRecord(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
      ),
   ],
   attraction_rows=[
      ItineraryAttractionRecord(
         attraction=CAROUSEL,
         old_likelihood=None,
         new_likelihood=None,
      ),
   ],
)

CLEARED_ITINERARY = ItineraryBuilder.build(
   date=DATE_2026_06_15,
   selected_exhibits=[],
   animals=[
      Animal(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA ),
   ],
   attractions=[
      Attraction( name=CAROUSEL, free_with_admission=0 ),
   ],
   transportations=[],
   transportation_stations=[],
   guardians_talks=[],
   wild_encounters=[],
   events=[],
   arrival_time=TIME_9_30_AM,
   departure_time=TIME_5_00_PM )


def _cleared_save_result(
      conn: sqlite3.Connection,
      status: ItineraryErrorType,
      **context: object ) -> ItinerarySaveResult:
   return ItinerarySaveResult(
      status=status,
      reasons=[],
      itinerary=CLEARED_ITINERARY )


@pytest.fixture
def unschedule_all_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   yield conn
   conn.close()


@pytest.fixture
def stub_unschedule_all_context( monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.operations.all_itinerary_items_unscheduler.ItineraryScheduleContextBuilder.build',
      lambda **kwargs: ITINERARY_CONTEXT )


def Test_UnscheduleAll_TestScheduledGuestItems_ExpectClearedSchedules(
      unschedule_all_conn: sqlite3.Connection,
      stub_unschedule_all_context: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   cleared_label = 'cleared'
   cleared: list[ str ] = []
   fetch_calls = [ SCHEDULED_SAVED_ITINERARY, UNSCHEDULED_SAVED_ITINERARY ]
   monkeypatch.setattr(
      'api.itinerary.operations.all_itinerary_items_unscheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: fetch_calls.pop( 0 ) )
   monkeypatch.setattr(
      'api.itinerary.operations.all_itinerary_items_unscheduler.ItineraryScheduleClearer.clear_all',
      lambda conn: cleared.append( cleared_label ) )
   monkeypatch.setattr(
      'api.itinerary.operations.all_itinerary_items_unscheduler.ItineraryBuilder.build_current',
      lambda saved_itinerary, **context: CLEARED_ITINERARY )

   result = AllItineraryItemsUnscheduler.unschedule_all(
      unschedule_all_conn,
      animal_coordinator=AnimalCoordinator,
      attraction_coordinator=AttractionCoordinator,
      guardians_coordinator=GuardiansCoordinator,
      wild_encounter_coordinator=WildEncounterCoordinator )

   assert cleared == [ cleared_label ]
   assert result.status == ItineraryErrorType.SUCCESS
   assert result.itinerary.animals[ Position.FIRST ].start_time is (
      CLEARED_ITINERARY.animals[ Position.FIRST ].start_time )
   assert result.itinerary.attractions[ Position.FIRST ].start_time is (
      CLEARED_ITINERARY.attractions[ Position.FIRST ].start_time )
   assert result.itinerary.events == CLEARED_ITINERARY.events


def Test_UnscheduleAll_TestScheduledGuestItems_ExpectArrivalDeparturePreserved(
      unschedule_all_conn: sqlite3.Connection,
      stub_unschedule_all_context: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   fetch_calls = [ SCHEDULED_SAVED_ITINERARY, UNSCHEDULED_SAVED_ITINERARY ]
   monkeypatch.setattr(
      'api.itinerary.operations.all_itinerary_items_unscheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: fetch_calls.pop( 0 ) )
   monkeypatch.setattr(
      'api.itinerary.operations.all_itinerary_items_unscheduler.ItineraryScheduleClearer.clear_all',
      lambda conn: None )
   monkeypatch.setattr(
      'api.itinerary.operations.all_itinerary_items_unscheduler.ItineraryBuilder.build_current',
      lambda saved_itinerary, **context: CLEARED_ITINERARY )

   result = AllItineraryItemsUnscheduler.unschedule_all(
      unschedule_all_conn,
      animal_coordinator=AnimalCoordinator,
      attraction_coordinator=AttractionCoordinator,
      guardians_coordinator=GuardiansCoordinator,
      wild_encounter_coordinator=WildEncounterCoordinator )

   assert result.itinerary.arrival_time == CLEARED_ITINERARY.arrival_time
   assert result.itinerary.departure_time == CLEARED_ITINERARY.departure_time


def Test_UnscheduleAll_TestEmptyItinerary_ExpectError(
      unschedule_all_conn: sqlite3.Connection,
      stub_unschedule_all_context: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.operations.all_itinerary_items_unscheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SavedItinerary(
         date_value=None,
         arrival_time=None,
         departure_time=None,
      ) )
   monkeypatch.setattr(
      ItinerarySaveResultBuilder,
      'save_result',
      _cleared_save_result )

   result = AllItineraryItemsUnscheduler.unschedule_all(
      unschedule_all_conn,
      animal_coordinator=AnimalCoordinator,
      attraction_coordinator=AttractionCoordinator,
      guardians_coordinator=GuardiansCoordinator,
      wild_encounter_coordinator=WildEncounterCoordinator )

   assert result.status == ItineraryErrorType.UNSCHEDULE_ALL_NOTHING_SCHEDULED


def Test_UnscheduleAll_TestNothingGuestScheduled_ExpectError(
      unschedule_all_conn: sqlite3.Connection,
      stub_unschedule_all_context: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.operations.all_itinerary_items_unscheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: UNSCHEDULED_SAVED_ITINERARY )
   monkeypatch.setattr(
      ItinerarySaveResultBuilder,
      'save_result',
      _cleared_save_result )

   result = AllItineraryItemsUnscheduler.unschedule_all(
      unschedule_all_conn,
      animal_coordinator=AnimalCoordinator,
      attraction_coordinator=AttractionCoordinator,
      guardians_coordinator=GuardiansCoordinator,
      wild_encounter_coordinator=WildEncounterCoordinator )

   assert result.status == ItineraryErrorType.UNSCHEDULE_ALL_NOTHING_SCHEDULED


def Test_UnscheduleAll_TestAlreadyUnscheduled_ExpectError(
      unschedule_all_conn: sqlite3.Connection,
      stub_unschedule_all_context: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   fetch_calls = [
      SCHEDULED_SAVED_ITINERARY,
      UNSCHEDULED_SAVED_ITINERARY,
      UNSCHEDULED_SAVED_ITINERARY,
   ]
   monkeypatch.setattr(
      'api.itinerary.operations.all_itinerary_items_unscheduler.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: fetch_calls.pop( 0 ) )
   monkeypatch.setattr(
      'api.itinerary.operations.all_itinerary_items_unscheduler.ItineraryScheduleClearer.clear_all',
      lambda conn: None )
   monkeypatch.setattr(
      'api.itinerary.operations.all_itinerary_items_unscheduler.ItineraryBuilder.build_current',
      lambda saved_itinerary, **context: CLEARED_ITINERARY )
   monkeypatch.setattr(
      ItinerarySaveResultBuilder,
      'save_result',
      _cleared_save_result )
   AllItineraryItemsUnscheduler.unschedule_all(
      unschedule_all_conn,
      animal_coordinator=AnimalCoordinator,
      attraction_coordinator=AttractionCoordinator,
      guardians_coordinator=GuardiansCoordinator,
      wild_encounter_coordinator=WildEncounterCoordinator )

   result = AllItineraryItemsUnscheduler.unschedule_all(
      unschedule_all_conn,
      animal_coordinator=AnimalCoordinator,
      attraction_coordinator=AttractionCoordinator,
      guardians_coordinator=GuardiansCoordinator,
      wild_encounter_coordinator=WildEncounterCoordinator )

   assert result.status == ItineraryErrorType.UNSCHEDULE_ALL_NOTHING_SCHEDULED
