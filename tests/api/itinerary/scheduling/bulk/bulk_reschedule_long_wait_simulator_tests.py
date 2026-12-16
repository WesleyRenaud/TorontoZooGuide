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
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.data_access.validated_itinerary import ValidatedItinerary
from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator import BulkRescheduleLongWaitSimulator
from api.models import Animal
from api.models import GuardiansTalk
from api.models.animal_diff import AnimalDiff
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType
from api.shared.enums import ItinerarySaveIssueItemType
from api.wild_encounters.coordinators.wild_encounter_coordinator import WildEncounterCoordinator

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICAN_RAINFOREST_PAVILION = TestPlaces.exhibits.AFRICAN_RAINFOREST_PAVILION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
DATE_2026_06_14 = DateValues.date_key_string( date( 2026, 6, 14 ) )
DATE_2026_06_15 = DateValues.date_key_string( date( 2026, 6, 15 ) )
SLENDER_TAILED_MEERKAT = 'Slender-Tailed Meerkat'
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_10_08_AM = DateValues.display_time_string( time( 10, 8 ) )
TIME_1_00_PM = DateValues.display_time_string( time( 13, 0 ) )
TIME_1_30_PM = DateValues.display_time_string( time( 13, 30 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )

VISIT_DATE = date( 2026, 6, 15 )

ITINERARY_CONTEXT = {
   'animal_coordinator': AnimalCoordinator,
   'attraction_coordinator': AttractionCoordinator,
   'guardians_coordinator': GuardiansCoordinator,
   'wild_encounter_coordinator': WildEncounterCoordinator,
   'visit_date_temp': None,
}

ISOLATED_TALK = GuardiansTalk(
   name=SLENDER_TAILED_MEERKAT,
   location=AFRICAN_RAINFOREST_PAVILION,
   x_coord=0.0,
   y_coord=0.0,
   start_time=TIME_1_00_PM,
   end_time=TIME_1_30_PM,
)

SAVED_ITINERARY = SavedItinerary(
   date_value=DATE_2026_06_15,
   arrival_time=TIME_9_30_AM,
   departure_time=TIME_5_00_PM,
   animal_rows=[
      ItineraryAnimalRecord(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         old_likelihood=None,
         new_likelihood=100,
         start_time=TIME_10_00_AM,
         end_time=TIME_10_08_AM,
      ),
   ],
)


@pytest.fixture
def long_wait_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   yield conn
   conn.close()


def Test_IsIsolatedAfterAdding_TestNotIsolatedOnCurrentItinerary_ExpectFalse(
      long_wait_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SAVED_ITINERARY )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.ItineraryBuilder.build_current',
      lambda saved_itinerary, **kwargs: ItineraryBuilder.empty() )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.FixedTimeItemLongWaitWarningBuilder.is_isolated_after_adding',
      lambda itinerary, new_item: False )

   result = BulkRescheduleLongWaitSimulator.is_isolated_after_adding(
      long_wait_conn,
      ISOLATED_TALK,
      propose_on_itinerary=lambda itinerary, new_item, context: itinerary,
      itinerary_context=ITINERARY_CONTEXT )

   assert result is False


def Test_IsIsolatedAfterAdding_TestIsolatedWithNoAnimalsToPack_ExpectTrue(
      long_wait_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   empty_saved = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
   )

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: empty_saved )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.ItineraryBuilder.build_current',
      lambda saved_itinerary, **kwargs: ItineraryBuilder.empty() )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.FixedTimeItemLongWaitWarningBuilder.is_isolated_after_adding',
      lambda itinerary, new_item: True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.BulkScheduleStopSelector.animals',
      lambda saved_itinerary, *, only_previously_scheduled: [] )

   result = BulkRescheduleLongWaitSimulator.is_isolated_after_adding(
      long_wait_conn,
      ISOLATED_TALK,
      propose_on_itinerary=lambda itinerary, new_item, context: itinerary,
      itinerary_context=ITINERARY_CONTEXT )

   assert result is True


def Test_IsIsolatedAfterAdding_TestProposedItineraryMissing_ExpectTrue(
      long_wait_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SAVED_ITINERARY )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.ItineraryBuilder.build_current',
      lambda saved_itinerary, **kwargs: ItineraryBuilder.empty() )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.FixedTimeItemLongWaitWarningBuilder.is_isolated_after_adding',
      lambda itinerary, new_item: True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.BulkScheduleStopSelector.animals',
      lambda saved_itinerary, *, only_previously_scheduled: [
         ItineraryAnimalRecord(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            old_likelihood=None,
            new_likelihood=100,
            start_time=TIME_10_00_AM,
            end_time=TIME_10_08_AM,
         ),
      ] )

   result = BulkRescheduleLongWaitSimulator.is_isolated_after_adding(
      long_wait_conn,
      ISOLATED_TALK,
      propose_on_itinerary=lambda itinerary, new_item, context: None,
      itinerary_context=ITINERARY_CONTEXT )

   assert result is True


def Test_NewlyAddedReason_TestNoIsolatedNewItems_ExpectNone(
      long_wait_conn: sqlite3.Connection ) -> None:
   validated = ValidatedItinerary(
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animals=[
         AnimalDiff(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            old_likelihood=None,
            new_likelihood=100,
            start_time=TIME_10_00_AM,
            end_time=TIME_10_08_AM ),
      ],
      attractions=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
   )

   result = BulkRescheduleLongWaitSimulator.newly_added_reason(
      long_wait_conn,
      validated,
      visit_date=VISIT_DATE,
      itinerary_context=ITINERARY_CONTEXT,
      saved_itinerary=SavedItinerary(
         date_value=DATE_2026_06_14,
         arrival_time=TIME_9_30_AM,
         departure_time=TIME_5_00_PM,
      ) )

   assert result is None


def Test_NewlyAddedReason_TestIsolatedNewTalk_ExpectLongWaitReason(
      long_wait_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   validated = ValidatedItinerary(
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animals=[],
      attractions=[],
      guardians_talks=[
         GuardiansTalkDiff(
            name=SLENDER_TAILED_MEERKAT,
            is_deleted=False,
            start_time=TIME_1_00_PM,
            end_time=TIME_1_30_PM,
            location=AFRICAN_RAINFOREST_PAVILION ),
      ],
      wild_encounters=[],
      events=[],
   )
   packed_itinerary = ItineraryBuilder.empty()
   packed_itinerary.animals = [
      Animal(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         start_time=TIME_10_00_AM,
         end_time=TIME_10_08_AM ),
   ]

   monkeypatch.setattr(
      BulkRescheduleLongWaitSimulator,
      '_has_newly_added_isolated_fixed_time_items',
      lambda validated_itinerary, item_type, *, saved_itinerary: (
         item_type == ItinerarySaveIssueItemType.GUARDIANS_TALK ) )
   monkeypatch.setattr(
      BulkRescheduleLongWaitSimulator,
      '_newly_added_long_wait_items_for_type',
      lambda validated_itinerary, item_type, *, packed_itinerary, saved_itinerary: (
         validated_itinerary.guardians_talks
         if item_type == ItinerarySaveIssueItemType.GUARDIANS_TALK
         else [] ) )

   reason = BulkRescheduleLongWaitSimulator.newly_added_reason(
      long_wait_conn,
      validated,
      visit_date=VISIT_DATE,
      itinerary_context=ITINERARY_CONTEXT,
      saved_itinerary=SavedItinerary(
         date_value=DATE_2026_06_14,
         arrival_time=TIME_9_30_AM,
         departure_time=TIME_5_00_PM,
      ) )

   assert reason is not None
   assert reason.code == ItineraryErrorType.FIXED_TIME_ITEM_LONG_WAIT
   assert [ item.name for item in reason.items ] == [ SLENDER_TAILED_MEERKAT ]
