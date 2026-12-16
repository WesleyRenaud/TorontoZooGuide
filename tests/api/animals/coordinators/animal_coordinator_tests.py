from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from datetime import time
import sqlite3
from typing import Any, cast

from api_test_support.test_places import TestPlaces
import pytest

from api.animals.coordinators.animal_coordinator import AnimalCoordinator
from api.animals.data_access.animal_enclosure_exhibit_name_provider import AnimalEnclosureExhibitNameProvider
from api.animals.data_access.animal_information_provider import AnimalInformationProvider
from api.animals.data_access.animal_off_display_exhibit_name_provider import AnimalOffDisplayExhibitNameProvider
from api.animals.data_access.animal_off_display_record import AnimalOffDisplayRecord
from api.animals.data_access.animal_off_display_species_name_provider import AnimalOffDisplaySpeciesNameProvider
from api.animals.data_access.animal_off_display_viewing_scope_provider import AnimalOffDisplayViewingScopeProvider
from api.animals.data_access.animal_species_name_provider import AnimalSpeciesNameProvider
from api.animals.data_access.animal_status_provider import AnimalStatusProvider
from api.animals.data_access.animal_viewable_on_day_provider import AnimalViewableOnDayProvider
from api.animals.data_access.animal_viewing_alert_exhibit_name_provider import AnimalViewingAlertExhibitNameProvider
from api.animals.data_access.animal_viewing_alert_provider import AnimalViewingAlertProvider
from api.animals.data_access.animal_viewing_alert_species_name_provider import AnimalViewingAlertSpeciesNameProvider
from api.animals.data_access.animal_viewing_scope_provider import AnimalViewingScopeProvider
from api.animals.data_access.animal_visibility_schedule_exhibit_name_provider import AnimalVisibilityScheduleExhibitNameProvider
from api.animals.data_access.animal_visibility_schedule_provider import AnimalVisibilityScheduleProvider
from api.animals.data_access.animal_visibility_schedule_species_name_provider import AnimalVisibilityScheduleSpeciesNameProvider
from api.animals.data_access.enclosure_off_display_month_provider import EnclosureOffDisplayMonthProvider
from api.animals.domain.animal_viewability_builder import AnimalViewabilityBuilder
from api.animals.domain.animal_viewability_context_builder import AnimalViewabilityContextBuilder
from api.animals.domain.animal_viewing_scope import AnimalViewingScope
from api.animals.domain.enclosure_off_display_month import EnclosureOffDisplayMonth
from api.animals.domain.itinerary_animal_records_filter_builder import ItineraryAnimalRecordsFilterBuilder
from api.animals.domain.seasonal_off_display_animal import SeasonalOffDisplayAnimal
from api.animals.domain.seasonal_off_display_animal_builder import SeasonalOffDisplayAnimalBuilder
from api.animals.scheduling.animal_limited_viewing_schedule import AnimalLimitedViewingSchedule
from api.animals.scheduling.animal_limited_viewing_schedule_builder import AnimalLimitedViewingScheduleBuilder
from api.animals.search.animals_matching_query_builder import AnimalsMatchingQueryBuilder
from api.animals.status.animal_off_display_status import AnimalOffDisplayStatus
from api.animals.status.animal_off_display_status_builder import AnimalOffDisplayStatusBuilder
from api.animals.status.animal_viewing_alert import AnimalViewingAlert
from api.animals.status.animal_viewing_alert_builder import AnimalViewingAlertBuilder
from api.attractions.coordinators.attraction_coordinator import AttractionCoordinator
from api.guardians.coordinators.guardians_coordinator import GuardiansCoordinator
from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_attraction_record import ItineraryAttractionRecord
from api.itinerary.data_access.itinerary_guardians_talk_record import ItineraryGuardiansTalkRecord
from api.itinerary.data_access.itinerary_wild_encounter_record import ItineraryWildEncounterRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.data_access.validated_itinerary import ValidatedItinerary
from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.results.itinerary_save_result import ItinerarySaveResult
from api.itinerary.routing.itinerary_stop import ItineraryStop
from api.itinerary.routing.loop_schedule_pin import LoopSchedulePin
from api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator import BulkRescheduleLongWaitSimulator
from api.itinerary.scheduling.bulk.loop_schedule_slot import LoopScheduleSlot
from api.itinerary.scheduling.items.prepared_schedule_window import PreparedScheduleWindow
from api.itinerary.scheduling.items.schedule_window_preparer import ScheduleWindowPreparer
from api.models import Animal
from api.models import Attraction
from api.models import GuardiansTalk
from api.models import Itinerary
from api.models import WildEncounter
from api.models.animal_diff import AnimalDiff
from api.models.attraction_diff import AttractionDiff
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.models.wild_encounter_diff import WildEncounterDiff
from api.request_connection_provider import RequestConnectionProvider
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType
from api.shared.enums import ItinerarySaveIssueItemType
from api.shared.enums import ScheduleItemKind
from api.shared.enums.position import Position
from api.types import Types
from api.wild_encounters.coordinators.wild_encounter_coordinator import WildEncounterCoordinator

AFRICAN_PENGUIN = TestPlaces.animals.AFRICAN_PENGUIN
AFRICAN_RAINFOREST_PAVILION = TestPlaces.exhibits.AFRICAN_RAINFOREST_PAVILION
DATE_2026_06_14 = DateValues.date_key_string( date( 2026, 6, 14 ) )
DATE_2026_06_15 = DateValues.date_key_string( date( 2026, 6, 15 ) )
DATE_2026_09_16 = DateValues.date_key_string( date( 2026, 9, 16 ) )
DATE_2026_11_01 = DateValues.date_key_string( date( 2026, 11, 1 ) )
DATE_2026_11_02 = DateValues.date_key_string( date( 2026, 11, 2 ) )
FEMALE_HERD = 'Female Herd'
INDO_MALAYA_OUTDOOR = TestPlaces.exhibits.INDO_MALAYA_OUTDOOR
MALE_HERD = 'Male Herd'
SAVANNA_RENO = 'Savanna reno'
TIME_10_30_AM = DateValues.display_time_string( time( 10, 30 ) )
TIME_10_38_AM = DateValues.display_time_string( time( 10, 38 ) )
TIME_11_00_AM = DateValues.display_time_string( time( 11, 0 ) )
TIME_12_00_PM = DateValues.display_time_string( time( 12, 0 ) )

VISIT_DATE = date( 2026, 6, 15 )
LION_SPECIES = TestPlaces.animals.AFRICAN_LION
LION_EXHIBIT = TestPlaces.exhibits.AFRICA_SAVANNA
SPLASH_ISLAND = TestPlaces.attractions.SPLASH_ISLAND
MEERKAT_TALK = 'Slender-Tailed Meerkat'
ARRIVAL_TIME = DateValues.display_time_string( time( 9, 30 ) )
DEPARTURE_TIME = DateValues.display_time_string( time( 17, 0 ) )
ANIMAL_START = DateValues.display_time_string( time( 10, 0 ) )
ANIMAL_END = DateValues.add_minutes_to_time( ANIMAL_START, 8 )
TALK_START = DateValues.display_time_string( time( 13, 0 ) )
TALK_END = DateValues.add_minutes_to_time( TALK_START, 30 )
ATTRACTION_START = DateValues.display_time_string( time( 14, 0 ) )
ATTRACTION_END = DateValues.add_minutes_to_time( ATTRACTION_START, 60 )
WINDOW_ANCHOR_SECONDS = 9 * 3600 + 30 * 60
WINDOW_END_SECONDS = 17 * 3600

ITINERARY_CONTEXT = {
   'animal_coordinator': AnimalCoordinator,
   'attraction_coordinator': AttractionCoordinator,
   'guardians_coordinator': GuardiansCoordinator,
   'wild_encounter_coordinator': WildEncounterCoordinator,
   'visit_date_temp': None,
}

ISOLATED_TALK = GuardiansTalk(
   name=MEERKAT_TALK,
   location=AFRICAN_RAINFOREST_PAVILION,
   x_coord=0.0,
   y_coord=0.0,
   start_time=TALK_START,
   end_time=TALK_END,
)

SAVED_ITINERARY = SavedItinerary(
   date_value=DATE_2026_06_15,
   arrival_time=ARRIVAL_TIME,
   departure_time=DEPARTURE_TIME,
   animal_rows=[
      ItineraryAnimalRecord(
         species=LION_SPECIES,
         exhibit=LION_EXHIBIT,
         old_likelihood=None,
         new_likelihood=100,
         start_time=ANIMAL_START,
         end_time=ANIMAL_END,
      ),
   ],
)

LION_ANIMAL_ROW = ItineraryAnimalRecord(
   species=LION_SPECIES,
   exhibit=LION_EXHIBIT,
   old_likelihood=None,
   new_likelihood=100,
   start_time=ANIMAL_START,
   end_time=ANIMAL_END,
)


QUERY = 'lion'
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
MESSAGE = 'Behind the scenes.'
DAILY_START = ANIMAL_START
DAILY_END = DateValues.display_time_string( time( 16, 0 ) )
SPECIES = LION_SPECIES
EXHIBIT = LION_EXHIBIT
VISIT_DAY = 15
VISIT_MONTH = 'June'
VISIT_YEAR = 2026

ANIMAL = Animal(
   species=SPECIES,
   exhibit=EXHIBIT )

@dataclass
class StubConnection:
   pass


STUB_CONNECTION = cast( Types.Connection, StubConnection() )


@pytest.fixture
def stub_request_connection( monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( RequestConnectionProvider, 'get', lambda: STUB_CONNECTION )


def _animal(
      species: str,
      exhibit: str,
      enclosure_name: str | None = None ) -> Animal:
   return Animal(
      species=species,
      exhibit=exhibit,
      enclosure_name=enclosure_name )

@pytest.fixture
def long_wait_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   yield conn
   conn.close()


def _lion_animal(
      *,
      start_time: str | None = ANIMAL_START,
      end_time: str | None = ANIMAL_END,
      covered_by_talk: bool = False,
   ) -> Animal:
   return Animal(
      species=LION_SPECIES,
      exhibit=LION_EXHIBIT,
      start_time=start_time,
      end_time=end_time,
      covered_by_talk=covered_by_talk )


def _splash_attraction(
      *,
      start_time: str | None = ATTRACTION_START,
      end_time: str | None = ATTRACTION_END,
   ) -> Attraction:
   return Attraction(
      name=SPLASH_ISLAND,
      free_with_admission=True,
      start_time=start_time,
      end_time=end_time )


def _timed_itinerary() -> Itinerary:
   return ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[ LION_EXHIBIT ],
      animals=[ _lion_animal() ],
      attractions=[ _splash_attraction() ],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[ ISOLATED_TALK ],
      wild_encounters=[],
      events=[],
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME )


class _SavedAnimalCoordinator:
   animals: list[ Animal ] = []


   @staticmethod
   def get_animals_for_saved_itinerary( **_kwargs: object ) -> list[ Animal ]:
      return _SavedAnimalCoordinator.animals


class _SavedAttractionCoordinator:
   attractions: list[ Attraction ] = []


   @staticmethod
   def get_attractions_for_saved_itinerary( **_kwargs: object ) -> list[ Attraction ]:
      return _SavedAttractionCoordinator.attractions


class _SavedGuardiansCoordinator:
   talks: list[ GuardiansTalk ] = []


   @staticmethod
   def get_guardians_talks_for_saved_itinerary(
         _talk_rows: list[ ItineraryGuardiansTalkRecord ] ) -> list[ GuardiansTalk ]:
      return _SavedGuardiansCoordinator.talks


class _SavedWildEncounterCoordinator:
   encounters: list[ WildEncounter ] = []


   @staticmethod
   def get_wild_encounters_for_saved_itinerary(
         _encounter_rows: list[ ItineraryWildEncounterRecord ] ) -> list[ WildEncounter ]:
      return _SavedWildEncounterCoordinator.encounters


class _PreparedSlotSink:
   slots: list[ LoopScheduleSlot ] = []
   persist: bool


   def __init__( self, *, persist: bool ) -> None:
      self.persist = persist
      self.slots = list( _PreparedSlotSink.slots )


class _ViewabilityContext:
   calendar_month = 6
   day_of_month = 15
   target_date = VISIT_DATE
   temp = 22.0
   sigma = 2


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

   flag = BulkRescheduleLongWaitSimulator.is_isolated_after_adding(
      long_wait_conn,
      ISOLATED_TALK,
      propose_on_itinerary=lambda itinerary, new_item, context: itinerary,
      itinerary_context=ITINERARY_CONTEXT )

   assert flag is False


def Test_IsIsolatedAfterAdding_TestIsolatedWithNoAnimalsToPack_ExpectTrue(
      long_wait_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   empty_saved = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME,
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

   flag = BulkRescheduleLongWaitSimulator.is_isolated_after_adding(
      long_wait_conn,
      ISOLATED_TALK,
      propose_on_itinerary=lambda itinerary, new_item, context: itinerary,
      itinerary_context=ITINERARY_CONTEXT )

   assert flag is True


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
      lambda saved_itinerary, *, only_previously_scheduled: [ LION_ANIMAL_ROW ] )

   flag = BulkRescheduleLongWaitSimulator.is_isolated_after_adding(
      long_wait_conn,
      ISOLATED_TALK,
      propose_on_itinerary=lambda itinerary, new_item, context: None,
      itinerary_context=ITINERARY_CONTEXT )

   assert flag is True


def Test_IsIsolatedAfterAdding_TestFullPackPathStillIsolated_ExpectTrue(
      long_wait_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   proposed = _timed_itinerary()
   packed = _timed_itinerary()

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
      lambda saved_itinerary, *, only_previously_scheduled: [ LION_ANIMAL_ROW ] )
   monkeypatch.setattr(
      BulkRescheduleLongWaitSimulator,
      'pack_animals_in_memory',
      lambda conn, itinerary, *, animals_to_schedule, itinerary_context: packed )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.FixedTimeItemLongWaitWarningBuilder.time_block_is_isolated_on_schedule',
      lambda new_item_block, schedule_blocks: True )

   flag = BulkRescheduleLongWaitSimulator.is_isolated_after_adding(
      long_wait_conn,
      ISOLATED_TALK,
      propose_on_itinerary=lambda itinerary, new_item, context: proposed,
      itinerary_context=ITINERARY_CONTEXT )

   assert flag is True


def Test_IsIsolatedAfterAdding_TestPackReturnsNone_ExpectTrue(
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
      lambda saved_itinerary, *, only_previously_scheduled: [ LION_ANIMAL_ROW ] )
   monkeypatch.setattr(
      BulkRescheduleLongWaitSimulator,
      'pack_animals_in_memory',
      lambda conn, itinerary, *, animals_to_schedule, itinerary_context: None )

   flag = BulkRescheduleLongWaitSimulator.is_isolated_after_adding(
      long_wait_conn,
      ISOLATED_TALK,
      propose_on_itinerary=lambda itinerary, new_item, context: itinerary,
      itinerary_context=ITINERARY_CONTEXT )

   assert flag is True


def Test_NewlyAddedReason_TestNoIsolatedNewItems_ExpectNone(
      long_wait_conn: sqlite3.Connection ) -> None:
   validated = ValidatedItinerary(
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME,
      animals=[
         AnimalDiff(
            species=LION_SPECIES,
            exhibit=LION_EXHIBIT,
            old_likelihood=None,
            new_likelihood=100,
            start_time=ANIMAL_START,
            end_time=ANIMAL_END ),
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
         arrival_time=ARRIVAL_TIME,
         departure_time=DEPARTURE_TIME,
      ) )

   assert result is None


def Test_NewlyAddedReason_TestIsolatedNewTalk_ExpectLongWaitReason(
      long_wait_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   validated = ValidatedItinerary(
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME,
      animals=[],
      attractions=[],
      guardians_talks=[
         GuardiansTalkDiff(
            name=MEERKAT_TALK,
            is_deleted=False,
            start_time=TALK_START,
            end_time=TALK_END,
            location=AFRICAN_RAINFOREST_PAVILION ),
      ],
      wild_encounters=[],
      events=[],
   )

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
         arrival_time=ARRIVAL_TIME,
         departure_time=DEPARTURE_TIME,
      ) )

   assert reason is not None
   assert reason.code == ItineraryErrorType.FIXED_TIME_ITEM_LONG_WAIT
   assert [ item.name for item in reason.items ] == [ MEERKAT_TALK ]


def Test_ItineraryWithClearedAnimalTimes_TestClearsAnimalAndAttractionTimes_ExpectNoneTimes() -> None:
   itinerary = _timed_itinerary()

   cleared = BulkRescheduleLongWaitSimulator._itinerary_with_cleared_animal_times( itinerary )

   assert cleared.animals[ Position.FIRST ].start_time is None
   assert cleared.animals[ Position.FIRST ].end_time is None
   assert cleared.animals[ Position.FIRST ].covered_by_talk is False
   assert cleared.attractions[ Position.FIRST ].start_time is None
   assert cleared.attractions[ Position.FIRST ].end_time is None
   assert cleared.guardians_talks[ Position.FIRST ].start_time == TALK_START
   assert itinerary.animals[ Position.FIRST ].start_time == ANIMAL_START


def Test_ApplySlotsToItineraryAnimals_TestAnimalAndAttractionSlots_ExpectTimesApplied() -> None:
   itinerary = _timed_itinerary()
   itinerary.animals[ Position.FIRST ].start_time = None
   itinerary.animals[ Position.FIRST ].end_time = None
   itinerary.attractions[ Position.FIRST ].start_time = None
   itinerary.attractions[ Position.FIRST ].end_time = None
   animal_row = ItineraryAnimalRecord(
      species=LION_SPECIES,
      exhibit=LION_EXHIBIT,
      old_likelihood=None,
      new_likelihood=100 )
   attraction_row = ItineraryAttractionRecord(
      attraction=SPLASH_ISLAND,
      old_likelihood=None,
      new_likelihood=100 )
   slots = [
      LoopScheduleSlot( animal_row, TIME_10_30_AM, TIME_10_38_AM ),
      LoopScheduleSlot( attraction_row, TIME_11_00_AM, TIME_12_00_PM ),
   ]

   BulkRescheduleLongWaitSimulator._apply_slots_to_itinerary_animals( itinerary, slots )

   assert itinerary.animals[ Position.FIRST ].start_time == TIME_10_30_AM
   assert itinerary.animals[ Position.FIRST ].end_time == TIME_10_38_AM
   assert itinerary.attractions[ Position.FIRST ].start_time == TIME_11_00_AM
   assert itinerary.attractions[ Position.FIRST ].end_time == TIME_12_00_PM


def Test_ApplyTalkCovered_TestMatchingAnimal_ExpectTalkTimesAndCovered() -> None:
   itinerary = _timed_itinerary()
   itinerary.animals[ Position.FIRST ].start_time = None
   itinerary.animals[ Position.FIRST ].end_time = None
   animal_row = ItineraryAnimalRecord(
      species=LION_SPECIES,
      exhibit=LION_EXHIBIT,
      old_likelihood=None,
      new_likelihood=100 )
   loop_pin = LoopSchedulePin(
      loop_id='africa_savanna',
      viewing_spot_index=0,
      stop=ItineraryStop(
         walk_node_ids=[ 'n-talk' ],
         schedule_item_kind=ScheduleItemKind.GUARDIANS_TALK,
         item_key=MEERKAT_TALK,
         start_time=TALK_START,
         end_time=TALK_END ),
      start_seconds=13 * 3600,
      end_seconds=13 * 3600 + 30 * 60 )

   BulkRescheduleLongWaitSimulator._apply_talk_covered_to_itinerary_animals(
      itinerary,
      { animal_row.viewing_spot_key(): ( animal_row, loop_pin ) } )

   assert itinerary.animals[ Position.FIRST ].start_time == TALK_START
   assert itinerary.animals[ Position.FIRST ].end_time == TALK_END
   assert itinerary.animals[ Position.FIRST ].covered_by_talk is True


def Test_ApplyAttractionCovered_TestMatchingAnimalAndTimedAttraction_ExpectCovered() -> None:
   itinerary = _timed_itinerary()
   itinerary.animals[ Position.FIRST ].start_time = None
   itinerary.animals[ Position.FIRST ].end_time = None
   animal_row = ItineraryAnimalRecord(
      species=LION_SPECIES,
      exhibit=LION_EXHIBIT,
      old_likelihood=None,
      new_likelihood=100 )

   BulkRescheduleLongWaitSimulator._apply_attraction_covered_to_itinerary_animals(
      itinerary,
      { animal_row.viewing_spot_key(): ( animal_row, SPLASH_ISLAND ) } )

   assert itinerary.animals[ Position.FIRST ].start_time == ATTRACTION_START
   assert itinerary.animals[ Position.FIRST ].end_time == ATTRACTION_END
   assert itinerary.animals[ Position.FIRST ].covered_by_talk is True


def Test_ApplyAttractionCovered_TestAttractionMissingTimes_ExpectAnimalUnchanged() -> None:
   itinerary = _timed_itinerary()
   itinerary.animals[ Position.FIRST ].start_time = None
   itinerary.animals[ Position.FIRST ].end_time = None
   itinerary.attractions[ Position.FIRST ].start_time = None
   itinerary.attractions[ Position.FIRST ].end_time = None
   animal_row = ItineraryAnimalRecord(
      species=LION_SPECIES,
      exhibit=LION_EXHIBIT,
      old_likelihood=None,
      new_likelihood=100 )

   BulkRescheduleLongWaitSimulator._apply_attraction_covered_to_itinerary_animals(
      itinerary,
      { animal_row.viewing_spot_key(): ( animal_row, SPLASH_ISLAND ) } )

   assert itinerary.animals[ Position.FIRST ].start_time is None
   assert itinerary.animals[ Position.FIRST ].covered_by_talk is False


def Test_BuildItineraryFromProposedItems_TestCoordinatorStubs_ExpectBuiltItinerary(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   validated = ValidatedItinerary(
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME,
      animals=[
         AnimalDiff(
            species=LION_SPECIES,
            exhibit=LION_EXHIBIT,
            old_likelihood=None,
            new_likelihood=100,
            start_time=ANIMAL_START,
            end_time=ANIMAL_END ),
      ],
      attractions=[
         AttractionDiff(
            name=SPLASH_ISLAND,
            old_likelihood=None,
            new_likelihood=100,
            start_time=ATTRACTION_START,
            end_time=ATTRACTION_END ),
      ],
      guardians_talks=[
         GuardiansTalkDiff(
            name=MEERKAT_TALK,
            is_deleted=False,
            start_time=TALK_START,
            end_time=TALK_END ),
      ],
      wild_encounters=[
         WildEncounterDiff(
            name=TestPlaces.encounters.GIRAFFE_ENCOUNTER,
            is_deleted=False,
            start_time=ATTRACTION_END,
            end_time=DateValues.display_time_string( time( 15, 15 ) ) ),
      ],
      events=[],
   )
   built_animals = [ _lion_animal() ]
   built_attractions = [ _splash_attraction() ]
   built_talks = [ ISOLATED_TALK ]
   built_encounters: list[ WildEncounter ] = []
   _SavedAnimalCoordinator.animals = built_animals
   _SavedAttractionCoordinator.attractions = built_attractions
   _SavedGuardiansCoordinator.talks = built_talks
   _SavedWildEncounterCoordinator.encounters = built_encounters

   context = {
      'animal_coordinator': _SavedAnimalCoordinator,
      'attraction_coordinator': _SavedAttractionCoordinator,
      'guardians_coordinator': _SavedGuardiansCoordinator,
      'wild_encounter_coordinator': _SavedWildEncounterCoordinator,
      'visit_date_temp': None,
   }

   built = BulkRescheduleLongWaitSimulator._build_itinerary_from_proposed_items(
      validated,
      visit_date=VISIT_DATE,
      itinerary_context=context )

   assert built.animals == built_animals
   assert built.attractions == built_attractions
   assert built.guardians_talks == built_talks
   assert built.arrival_time == ARRIVAL_TIME
   assert built.departure_time == DEPARTURE_TIME


def Test_PackAnimalsInMemory_TestEmptyAnimals_ExpectSameItinerary(
      long_wait_conn: sqlite3.Connection ) -> None:
   itinerary = _timed_itinerary()

   packed = BulkRescheduleLongWaitSimulator.pack_animals_in_memory(
      long_wait_conn,
      itinerary,
      animals_to_schedule=[],
      itinerary_context=ITINERARY_CONTEXT )

   assert packed is itinerary


def Test_PackAnimalsInMemory_TestZooHoursFail_ExpectNone(
      long_wait_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   itinerary = _timed_itinerary()

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SAVED_ITINERARY )
   monkeypatch.setattr(
      ScheduleWindowPreparer,
      'prepare_zoo_hours',
      lambda conn, saved_itinerary, **kwargs: ItinerarySaveResult(
         itinerary=ItineraryBuilder.empty(),
         status=ItineraryErrorType.SCHEDULE_WINDOW_UNAVAILABLE ) )

   result = BulkRescheduleLongWaitSimulator.pack_animals_in_memory(
      long_wait_conn,
      itinerary,
      animals_to_schedule=[ LION_ANIMAL_ROW ],
      itinerary_context=ITINERARY_CONTEXT )

   assert result is None


def Test_PackAnimalsInMemory_TestHappyPathWithStubs_ExpectSlotsAndCoverageApplied(
      long_wait_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   itinerary = _timed_itinerary()
   schedule_calls: list[ object ] = []
   applied_slots: list[ list[ LoopScheduleSlot ] ] = []
   talk_cover_calls: list[ object ] = []
   attraction_cover_calls: list[ object ] = []
   animal_row = ItineraryAnimalRecord(
      species=LION_SPECIES,
      exhibit=LION_EXHIBIT,
      old_likelihood=None,
      new_likelihood=100 )
   slot = LoopScheduleSlot( animal_row, DateValues.display_time_string( time( 10, 15 ) ), DateValues.display_time_string( time( 10, 23 ) ) )
   _PreparedSlotSink.slots = [ slot ]

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SAVED_ITINERARY )
   monkeypatch.setattr(
      ScheduleWindowPreparer,
      'prepare_zoo_hours',
      lambda conn, saved_itinerary, **kwargs: PreparedScheduleWindow(
         saved_itinerary=saved_itinerary,
         window=( WINDOW_ANCHOR_SECONDS, WINDOW_END_SECONDS ),
         visit_date=VISIT_DATE ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.WalkGraphProvider.fetch',
      lambda: { 'entrance_node_id': 'n-entrance' } )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.BulkScheduleWindowPreparer.start_state',
      lambda walk_graph, animal_rows, anchor_seconds: type(
         'StartState',
         (),
         {
            'schedule_anchor_seconds': anchor_seconds,
            'start_node_id': 'n-entrance',
         } )() )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.ItineraryStopResolver.resolve_fixed_time',
      lambda packing_itinerary: [] )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.BulkScheduleLoopPinAttacher.separate_boundaries_and_pins',
      lambda conn, packing_itinerary, fixed_time_stops: ( [], [] ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.ItineraryScheduleWindowPartitioner.partition',
      lambda start_seconds, day_end_seconds, boundary_stops: [
         type( 'Window', (), { 'start_seconds': start_seconds, 'end_seconds': day_end_seconds } )(),
      ] )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.BulkScheduleLoopPinAttacher.keep_completable',
      lambda schedule_windows, loop_pins: loop_pins )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.GuardiansTalkAnimalCoverer.keys_to_cover',
      lambda conn, loop_pins, animals_to_schedule: {} )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.AttractionAnimalCoverer.keys_to_cover',
      lambda conn, attraction_names, animals_to_schedule: {} )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.AttractionAnimalCoverer.merge_keys',
      lambda covered_by_talk, covered_by_attraction: set() )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.GuardiansTalkAnimalCoverer.excluding_covered',
      lambda animals_to_schedule, covered_keys: animals_to_schedule )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.MasterRouteLoopAnimalGrouper.group',
      lambda animals_to_pack: [ animals_to_pack ] )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.LoopScheduleUnitBuilder.build',
      lambda sorted_loop_groups: [ object() ] )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.BulkScheduleLoopPinAttacher.attach_to_windows',
      lambda schedule_windows, loop_pins: schedule_windows )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.LoopScheduleSlotSink',
      _PreparedSlotSink )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.MasterRouteLoopScheduler.schedule',
      lambda *args, **kwargs: schedule_calls.append( ( args, kwargs ) ) or ( [], WINDOW_ANCHOR_SECONDS ) )
   monkeypatch.setattr(
      BulkRescheduleLongWaitSimulator,
      '_apply_slots_to_itinerary_animals',
      lambda packing_itinerary, slots: applied_slots.append( list( slots ) ) )
   monkeypatch.setattr(
      BulkRescheduleLongWaitSimulator,
      '_apply_talk_covered_to_itinerary_animals',
      lambda packing_itinerary, covered_by_talk: talk_cover_calls.append( covered_by_talk ) )
   monkeypatch.setattr(
      BulkRescheduleLongWaitSimulator,
      '_apply_attraction_covered_to_itinerary_animals',
      lambda packing_itinerary, covered_by_attraction: attraction_cover_calls.append(
         covered_by_attraction ) )

   packed = BulkRescheduleLongWaitSimulator.pack_animals_in_memory(
      long_wait_conn,
      itinerary,
      animals_to_schedule=[ LION_ANIMAL_ROW ],
      itinerary_context=ITINERARY_CONTEXT )

   assert packed is not None
   assert packed.animals[ Position.FIRST ].start_time is None
   assert schedule_calls
   assert applied_slots == [ [ slot ] ]
   assert talk_cover_calls == [ {} ]
   assert attraction_cover_calls == [ {} ]


def Test_IsIsolatedAfterAdding_TestInvalidNewItemTimes_ExpectFalse(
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
      lambda saved_itinerary, *, only_previously_scheduled: [ LION_ANIMAL_ROW ] )
   monkeypatch.setattr(
      BulkRescheduleLongWaitSimulator,
      'pack_animals_in_memory',
      lambda conn, itinerary, *, animals_to_schedule, itinerary_context: _timed_itinerary() )

   invalid_talk = GuardiansTalk(
      name=MEERKAT_TALK,
      location=AFRICAN_RAINFOREST_PAVILION,
      x_coord=0.0,
      y_coord=0.0,
      start_time=None,
      end_time=None )

   flag = BulkRescheduleLongWaitSimulator.is_isolated_after_adding(
      long_wait_conn,
      invalid_talk,
      propose_on_itinerary=lambda itinerary, new_item, context: itinerary,
      itinerary_context=ITINERARY_CONTEXT )

   assert flag is False


def Test_NewlyAddedReason_TestTimedAnimalsPacked_ExpectPackedIsolationPath(
      long_wait_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   validated = ValidatedItinerary(
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME,
      animals=[
         AnimalDiff(
            species=LION_SPECIES,
            exhibit=LION_EXHIBIT,
            old_likelihood=None,
            new_likelihood=100,
            start_time=ANIMAL_START,
            end_time=ANIMAL_END ),
      ],
      attractions=[],
      guardians_talks=[
         GuardiansTalkDiff(
            name=MEERKAT_TALK,
            is_deleted=False,
            start_time=TALK_START,
            end_time=TALK_END,
            location=AFRICAN_RAINFOREST_PAVILION ),
      ],
      wild_encounters=[],
      events=[],
   )
   build_calls: list[ object ] = []
   pack_calls: list[ object ] = []

   monkeypatch.setattr(
      BulkRescheduleLongWaitSimulator,
      '_has_newly_added_isolated_fixed_time_items',
      lambda validated_itinerary, item_type, *, saved_itinerary: True )
   monkeypatch.setattr(
      BulkRescheduleLongWaitSimulator,
      '_build_itinerary_from_proposed_items',
      lambda validated_itinerary, *, visit_date, itinerary_context: (
         build_calls.append( validated_itinerary ) or _timed_itinerary() ) )
   monkeypatch.setattr(
      BulkRescheduleLongWaitSimulator,
      'pack_animals_in_memory',
      lambda conn, itinerary, *, animals_to_schedule, itinerary_context: (
         pack_calls.append( animals_to_schedule ) or _timed_itinerary() ) )
   monkeypatch.setattr(
      BulkRescheduleLongWaitSimulator,
      '_newly_added_long_wait_items_for_type',
      lambda validated_itinerary, item_type, *, packed_itinerary, saved_itinerary: (
         [ ISOLATED_TALK ]
         if packed_itinerary is not None and item_type == ItinerarySaveIssueItemType.GUARDIANS_TALK
         else [] ) )

   reason = BulkRescheduleLongWaitSimulator.newly_added_reason(
      long_wait_conn,
      validated,
      visit_date=VISIT_DATE,
      itinerary_context=ITINERARY_CONTEXT,
      saved_itinerary=SAVED_ITINERARY )

   assert reason is not None
   assert reason.code == ItineraryErrorType.FIXED_TIME_ITEM_LONG_WAIT
   assert build_calls
   assert pack_calls
   assert pack_calls[ Position.FIRST ][ Position.FIRST ].species == LION_SPECIES
   assert pack_calls[ Position.FIRST ][ Position.FIRST ].start_time == ANIMAL_START


def Test_NewlyAddedReason_TestIsolatedButNoIssueItems_ExpectNone(
      long_wait_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   validated = ValidatedItinerary(
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME,
      animals=[],
      attractions=[],
      guardians_talks=[
         GuardiansTalkDiff(
            name=MEERKAT_TALK,
            is_deleted=False,
            start_time=TALK_START,
            end_time=TALK_END ),
      ],
      wild_encounters=[],
      events=[],
   )

   monkeypatch.setattr(
      BulkRescheduleLongWaitSimulator,
      '_has_newly_added_isolated_fixed_time_items',
      lambda validated_itinerary, item_type, *, saved_itinerary: True )
   monkeypatch.setattr(
      BulkRescheduleLongWaitSimulator,
      '_newly_added_long_wait_items_for_type',
      lambda validated_itinerary, item_type, *, packed_itinerary, saved_itinerary: [] )

   result = BulkRescheduleLongWaitSimulator.newly_added_reason(
      long_wait_conn,
      validated,
      visit_date=VISIT_DATE,
      itinerary_context=ITINERARY_CONTEXT )

   assert result is None


def Test_NewlyAddedLongWaitItems_TestPackedItineraryFilters_ExpectMatchingNames(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   validated = ValidatedItinerary(
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME,
      animals=[],
      attractions=[],
      guardians_talks=[
         GuardiansTalkDiff(
            name=MEERKAT_TALK,
            is_deleted=False,
            start_time=TALK_START,
            end_time=TALK_END,
            location=AFRICAN_RAINFOREST_PAVILION ),
         GuardiansTalkDiff(
            name=LION_SPECIES,
            is_deleted=False,
            start_time=ATTRACTION_START,
            end_time=DateValues.display_time_string( time( 14, 30 ) ),
            location=LION_EXHIBIT ),
      ],
      wild_encounters=[],
      events=[],
   )
   packed = _timed_itinerary()

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.FixedTimeItemLongWaitWarningBuilder.isolated_from_itinerary',
      lambda itinerary, item_type: [ ISOLATED_TALK ] )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.FixedTimeItemLongWaitWarningBuilder.items_from_validated',
      lambda validated_itinerary, item_type: list( validated_itinerary.guardians_talks ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.FixedTimeItemLongWaitWarningBuilder.filter_newly_added_items',
      lambda saved_itinerary, isolated_items, item_type: isolated_items )

   items = BulkRescheduleLongWaitSimulator._newly_added_long_wait_items_for_type(
      validated,
      ItinerarySaveIssueItemType.GUARDIANS_TALK,
      packed_itinerary=packed,
      saved_itinerary=SAVED_ITINERARY )

   assert [ item.name for item in items ] == [ MEERKAT_TALK ]


def Test_HasNewlyAddedIsolated_TestNoSavedItinerary_ExpectBoolFromIsolated(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   validated = ValidatedItinerary(
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME,
      animals=[],
      attractions=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
   )

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.FixedTimeItemLongWaitWarningBuilder.isolated_from_validated_itinerary',
      lambda validated_itinerary, item_type: [ ISOLATED_TALK ] )

   result = BulkRescheduleLongWaitSimulator._has_newly_added_isolated_fixed_time_items(
      validated,
      ItinerarySaveIssueItemType.GUARDIANS_TALK,
      saved_itinerary=None )

   assert result is True

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.FixedTimeItemLongWaitWarningBuilder.isolated_from_validated_itinerary',
      lambda validated_itinerary, item_type: [] )

   result = BulkRescheduleLongWaitSimulator._has_newly_added_isolated_fixed_time_items(
      validated,
      ItinerarySaveIssueItemType.GUARDIANS_TALK,
      saved_itinerary=None )

   assert result is False


def Test_NewlyAddedLongWaitItems_TestNoSavedItinerary_ExpectAllIsolated(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   validated = ValidatedItinerary(
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME,
      animals=[],
      attractions=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
   )

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_reschedule_long_wait_simulator.FixedTimeItemLongWaitWarningBuilder.isolated_from_validated_itinerary',
      lambda validated_itinerary, item_type: [ ISOLATED_TALK ] )

   items = BulkRescheduleLongWaitSimulator._newly_added_long_wait_items_for_type(
      validated,
      ItinerarySaveIssueItemType.GUARDIANS_TALK,
      packed_itinerary=None,
      saved_itinerary=None )

   assert items == [ ISOLATED_TALK ]


def Test_ApplySlotsToItineraryAnimals_TestUnknownTargets_ExpectSkipped() -> None:
   itinerary = _timed_itinerary()
   original_animal_start = itinerary.animals[ Position.FIRST ].start_time
   original_attraction_start = itinerary.attractions[ Position.FIRST ].start_time
   unknown_animal = ItineraryAnimalRecord(
      species=TestPlaces.animals.CHEETAH,
      exhibit=INDO_MALAYA_OUTDOOR,
      old_likelihood=None,
      new_likelihood=100 )
   unknown_attraction = ItineraryAttractionRecord(
      attraction=TestPlaces.attractions.CONSERVATION_CAROUSEL,
      old_likelihood=None,
      new_likelihood=100 )

   BulkRescheduleLongWaitSimulator._apply_slots_to_itinerary_animals(
      itinerary,
      [
         LoopScheduleSlot( unknown_attraction, TIME_11_00_AM, TIME_12_00_PM ),
         LoopScheduleSlot( unknown_animal, TIME_10_30_AM, TIME_10_38_AM ),
      ] )

   assert itinerary.animals[ Position.FIRST ].start_time == original_animal_start
   assert itinerary.attractions[ Position.FIRST ].start_time == original_attraction_start


def Test_ApplyTalkCovered_TestAnimalNotOnItinerary_ExpectSkipped() -> None:
   itinerary = _timed_itinerary()
   unknown_animal = ItineraryAnimalRecord(
      species=TestPlaces.animals.CHEETAH,
      exhibit=INDO_MALAYA_OUTDOOR,
      old_likelihood=None,
      new_likelihood=100 )
   loop_pin = LoopSchedulePin(
      loop_id='indo_malaya',
      viewing_spot_index=0,
      stop=ItineraryStop(
         walk_node_ids=[ 'n-talk' ],
         schedule_item_kind=ScheduleItemKind.GUARDIANS_TALK,
         item_key=MEERKAT_TALK,
         start_time=TALK_START,
         end_time=TALK_END ),
      start_seconds=13 * 3600,
      end_seconds=13 * 3600 + 30 * 60 )

   BulkRescheduleLongWaitSimulator._apply_talk_covered_to_itinerary_animals(
      itinerary,
      { unknown_animal.viewing_spot_key(): ( unknown_animal, loop_pin ) } )

   assert itinerary.animals[ Position.FIRST ].covered_by_talk is False


def Test_ApplyAttractionCovered_TestMissingAnimalOrAttraction_ExpectSkipped() -> None:
   itinerary = _timed_itinerary()
   unknown_animal = ItineraryAnimalRecord(
      species=TestPlaces.animals.CHEETAH,
      exhibit=INDO_MALAYA_OUTDOOR,
      old_likelihood=None,
      new_likelihood=100 )
   lion_row = ItineraryAnimalRecord(
      species=LION_SPECIES,
      exhibit=LION_EXHIBIT,
      old_likelihood=None,
      new_likelihood=100 )

   BulkRescheduleLongWaitSimulator._apply_attraction_covered_to_itinerary_animals(
      itinerary,
      {
         unknown_animal.viewing_spot_key(): ( unknown_animal, SPLASH_ISLAND ),
         lion_row.viewing_spot_key(): ( lion_row, 'Missing Attraction' ),
      } )

   assert itinerary.animals[ Position.FIRST ].covered_by_talk is False
   assert itinerary.animals[ Position.FIRST ].start_time == ANIMAL_START


def Test_GetAnimalSpeciesNames_TestProviderNames_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      AnimalSpeciesNameProvider,
      'fetch_animal_species_names',
      lambda _conn: [ SPECIES ] )

   animal_species_names = AnimalCoordinator.get_animal_species_names()

   assert animal_species_names == [ SPECIES ]


def Test_GetOffDisplayRecords_TestProvider_ExpectRecords(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   record = AnimalOffDisplayRecord(
      species=SPECIES,
      is_off_display=True,
      start=DATE_2026_11_02,
      end=None,
      off_for_season=True )

   monkeypatch.setattr(
      AnimalStatusProvider,
      'fetch_off_display_records',
      lambda _conn: [ record ] )

   assert AnimalCoordinator.get_off_display_records() == [ record ]


def Test_GetSeasonalOffDisplayAnimals_TestRecords_ExpectBuiltAnimals(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   species = [ SPECIES ]
   records = [ AnimalOffDisplayRecord(
      species=SPECIES,
      is_off_display=True,
      start=DATE_2026_11_02,
      end=None,
      off_for_season=True,
   ) ]
   built = [ SeasonalOffDisplayAnimal(
      name=SPECIES,
      is_off_display=True,
      start=date( 2026, 11, 2 ),
      end=None,
      off_for_season=True,
   ) ]
   captured: dict[ str, object ] = {}

   monkeypatch.setattr( AnimalCoordinator, 'get_animal_species_names', lambda: species )
   monkeypatch.setattr( AnimalCoordinator, 'get_off_display_records', lambda: records )

   def build( **kwargs: object ) -> list[ SeasonalOffDisplayAnimal ]:
      captured.update( kwargs )
      return built

   monkeypatch.setattr( SeasonalOffDisplayAnimalBuilder, 'build', build )

   result = AnimalCoordinator.get_seasonal_off_display_animals()

   assert result is built
   assert captured[ 'species' ] is species
   assert captured[ 'records' ] is records


def Test_GetExhibitsForSpecies_TestProviderNames_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   def fetch_exhibit_names_for_species(
         _conn: Types.Connection,
         species: str ) -> list[ str ]:
      captured[ 'species' ] = species
      return [ EXHIBIT ]

   monkeypatch.setattr(
      AnimalEnclosureExhibitNameProvider,
      'fetch_exhibit_names_for_species',
      fetch_exhibit_names_for_species )

   exhibits_for_species = AnimalCoordinator.get_exhibits_for_species( species=SPECIES )

   assert exhibits_for_species == [ EXHIBIT ]
   assert captured == { 'species': SPECIES }


def Test_GetOffDisplayAnimalOptions_TestProviderNames_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   def fetch_off_display_species_names_in_exhibit(
         _conn: Types.Connection,
         today: str,
         exhibit: str,
         for_season_only: bool ) -> list[ str ]:
      captured[ 'today' ] = today
      captured[ 'exhibit' ] = exhibit
      captured[ 'for_season_only' ] = for_season_only
      return [ SPECIES ]

   monkeypatch.setattr(
      DateValues,
      'today_date_key',
      lambda: DATE_2026_09_16 )
   monkeypatch.setattr(
      AnimalOffDisplaySpeciesNameProvider,
      'fetch_off_display_species_names_in_exhibit',
      fetch_off_display_species_names_in_exhibit )

   off_display_animal_options = AnimalCoordinator.get_off_display_animal_options(
      exhibit=EXHIBIT,
      for_season_only=True )

   assert off_display_animal_options == [ SPECIES ]
   assert captured == {
      'today': DATE_2026_09_16,
      'exhibit': EXHIBIT,
      'for_season_only': True,
   }


def Test_GetOffDisplayAnimalOptions_TestBlankExhibit_ExpectProviderCalledWithoutExhibit(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   def fetch_off_display_species_names(
         _conn: Types.Connection,
         today: str,
         for_season_only: bool ) -> list[ str ]:
      captured[ 'today' ] = today
      captured[ 'for_season_only' ] = for_season_only
      return []

   monkeypatch.setattr(
      DateValues,
      'today_date_key',
      lambda: DATE_2026_09_16 )
   monkeypatch.setattr(
      AnimalOffDisplaySpeciesNameProvider,
      'fetch_off_display_species_names',
      fetch_off_display_species_names )

   off_display_animal_options = AnimalCoordinator.get_off_display_animal_options(
      exhibit=None,
      for_season_only=False )

   assert off_display_animal_options == []
   assert captured == {
      'today': DATE_2026_09_16,
      'for_season_only': False,
   }


def Test_GetOffDisplayExhibitOptions_TestProviderNames_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   def fetch_off_display_exhibit_names(
         _conn: Types.Connection,
         today: str,
         for_season_only: bool ) -> list[ str ]:
      captured[ 'today' ] = today
      captured[ 'for_season_only' ] = for_season_only
      return [ EXHIBIT ]

   monkeypatch.setattr(
      DateValues,
      'today_date_key',
      lambda: DATE_2026_09_16 )
   monkeypatch.setattr(
      AnimalOffDisplayExhibitNameProvider,
      'fetch_off_display_exhibit_names',
      fetch_off_display_exhibit_names )

   off_display_exhibit_options = AnimalCoordinator.get_off_display_exhibit_options(
      species='',
      for_season_only=True )

   assert off_display_exhibit_options == [ EXHIBIT ]
   assert captured == {
      'today': DATE_2026_09_16,
      'for_season_only': True,
   }


def Test_GetOffDisplayExhibitOptions_TestSpecies_ExpectProviderCalledWithSpecies(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   def fetch_off_display_exhibit_names_for_species(
         _conn: Types.Connection,
         today: str,
         species: str,
         for_season_only: bool ) -> list[ str ]:
      captured[ 'today' ] = today
      captured[ 'species' ] = species
      captured[ 'for_season_only' ] = for_season_only
      return [ EXHIBIT ]

   monkeypatch.setattr(
      DateValues,
      'today_date_key',
      lambda: DATE_2026_09_16 )
   monkeypatch.setattr(
      AnimalOffDisplayExhibitNameProvider,
      'fetch_off_display_exhibit_names_for_species',
      fetch_off_display_exhibit_names_for_species )

   off_display_exhibit_options = AnimalCoordinator.get_off_display_exhibit_options(
      species=SPECIES,
      for_season_only=False )

   assert off_display_exhibit_options == [ EXHIBIT ]
   assert captured == {
      'today': DATE_2026_09_16,
      'species': SPECIES,
      'for_season_only': False,
   }


def Test_GetAnimalVisibilityScheduleOptions_TestProviderNames_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   def fetch_visibility_schedule_species_names_in_exhibit(
         _conn: Types.Connection,
         today: str,
         exhibit: str ) -> list[ str ]:
      captured[ 'today' ] = today
      captured[ 'exhibit' ] = exhibit
      return [ SPECIES ]

   monkeypatch.setattr(
      DateValues,
      'today_date_key',
      lambda: DATE_2026_09_16 )
   monkeypatch.setattr(
      AnimalVisibilityScheduleSpeciesNameProvider,
      'fetch_visibility_schedule_species_names_in_exhibit',
      fetch_visibility_schedule_species_names_in_exhibit )

   animal_visibility_schedule_options = AnimalCoordinator.get_animal_visibility_schedule_options( exhibit=EXHIBIT )

   assert animal_visibility_schedule_options == [ SPECIES ]
   assert captured == {
      'today': DATE_2026_09_16,
      'exhibit': EXHIBIT,
   }


def Test_GetAnimalVisibilityScheduleOptions_TestBlankExhibit_ExpectProviderCalledWithoutExhibit(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   def fetch_visibility_schedule_species_names(
         _conn: Types.Connection,
         today: str ) -> list[ str ]:
      captured[ 'today' ] = today
      return []

   monkeypatch.setattr(
      DateValues,
      'today_date_key',
      lambda: DATE_2026_09_16 )
   monkeypatch.setattr(
      AnimalVisibilityScheduleSpeciesNameProvider,
      'fetch_visibility_schedule_species_names',
      fetch_visibility_schedule_species_names )

   animal_visibility_schedule_options = AnimalCoordinator.get_animal_visibility_schedule_options()

   assert animal_visibility_schedule_options == []
   assert captured == { 'today': DATE_2026_09_16 }


def Test_GetAnimalVisibilityScheduleExhibitOptions_TestProviderNames_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   def fetch_visibility_schedule_exhibit_names(
         _conn: Types.Connection,
         today: str ) -> list[ str ]:
      captured[ 'today' ] = today
      return [ EXHIBIT ]

   monkeypatch.setattr(
      DateValues,
      'today_date_key',
      lambda: DATE_2026_09_16 )
   monkeypatch.setattr(
      AnimalVisibilityScheduleExhibitNameProvider,
      'fetch_visibility_schedule_exhibit_names',
      fetch_visibility_schedule_exhibit_names )

   animal_visibility_schedule_exhibit_options = AnimalCoordinator.get_animal_visibility_schedule_exhibit_options( species='' )

   assert animal_visibility_schedule_exhibit_options == [ EXHIBIT ]
   assert captured == { 'today': DATE_2026_09_16 }


def Test_GetAnimalVisibilityScheduleExhibitOptions_TestSpecies_ExpectProviderCalledWithSpecies(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   def fetch_visibility_schedule_exhibit_names_for_species(
         _conn: Types.Connection,
         today: str,
         species: str ) -> list[ str ]:
      captured[ 'today' ] = today
      captured[ 'species' ] = species
      return [ EXHIBIT ]

   monkeypatch.setattr(
      DateValues,
      'today_date_key',
      lambda: DATE_2026_09_16 )
   monkeypatch.setattr(
      AnimalVisibilityScheduleExhibitNameProvider,
      'fetch_visibility_schedule_exhibit_names_for_species',
      fetch_visibility_schedule_exhibit_names_for_species )

   animal_visibility_schedule_exhibit_options = AnimalCoordinator.get_animal_visibility_schedule_exhibit_options(
      species=SPECIES )

   assert animal_visibility_schedule_exhibit_options == [ EXHIBIT ]
   assert captured == {
      'today': DATE_2026_09_16,
      'species': SPECIES,
   }


def Test_GetAnimalViewingAlertOptions_TestProviderNames_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   def fetch_viewing_alert_species_names_in_exhibit(
         _conn: Types.Connection,
         today: str,
         exhibit: str ) -> list[ str ]:
      captured[ 'today' ] = today
      captured[ 'exhibit' ] = exhibit
      return [ SPECIES ]

   monkeypatch.setattr(
      DateValues,
      'today_date_key',
      lambda: DATE_2026_09_16 )
   monkeypatch.setattr(
      AnimalViewingAlertSpeciesNameProvider,
      'fetch_viewing_alert_species_names_in_exhibit',
      fetch_viewing_alert_species_names_in_exhibit )

   animal_viewing_alert_options = AnimalCoordinator.get_animal_viewing_alert_options( exhibit=EXHIBIT )

   assert animal_viewing_alert_options == [ SPECIES ]
   assert captured == {
      'today': DATE_2026_09_16,
      'exhibit': EXHIBIT,
   }


def Test_GetAnimalViewingAlertOptions_TestBlankExhibit_ExpectProviderCalledWithoutExhibit(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   def fetch_viewing_alert_species_names(
         _conn: Types.Connection,
         today: str ) -> list[ str ]:
      captured[ 'today' ] = today
      return []

   monkeypatch.setattr(
      DateValues,
      'today_date_key',
      lambda: DATE_2026_09_16 )
   monkeypatch.setattr(
      AnimalViewingAlertSpeciesNameProvider,
      'fetch_viewing_alert_species_names',
      fetch_viewing_alert_species_names )

   animal_viewing_alert_options = AnimalCoordinator.get_animal_viewing_alert_options()

   assert animal_viewing_alert_options == []
   assert captured == { 'today': DATE_2026_09_16 }


def Test_GetAnimalViewingAlertExhibitOptions_TestProviderNames_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   def fetch_viewing_alert_exhibit_names(
         _conn: Types.Connection,
         today: str ) -> list[ str ]:
      captured[ 'today' ] = today
      return [ EXHIBIT ]

   monkeypatch.setattr(
      DateValues,
      'today_date_key',
      lambda: DATE_2026_09_16 )
   monkeypatch.setattr(
      AnimalViewingAlertExhibitNameProvider,
      'fetch_viewing_alert_exhibit_names',
      fetch_viewing_alert_exhibit_names )

   animal_viewing_alert_exhibit_options = AnimalCoordinator.get_animal_viewing_alert_exhibit_options( species='' )

   assert animal_viewing_alert_exhibit_options == [ EXHIBIT ]
   assert captured == { 'today': DATE_2026_09_16 }


def Test_GetAnimalViewingAlertExhibitOptions_TestSpecies_ExpectProviderCalledWithSpecies(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   def fetch_viewing_alert_exhibit_names_for_species(
         _conn: Types.Connection,
         today: str,
         species: str ) -> list[ str ]:
      captured[ 'today' ] = today
      captured[ 'species' ] = species
      return [ EXHIBIT ]

   monkeypatch.setattr(
      DateValues,
      'today_date_key',
      lambda: DATE_2026_09_16 )
   monkeypatch.setattr(
      AnimalViewingAlertExhibitNameProvider,
      'fetch_viewing_alert_exhibit_names_for_species',
      fetch_viewing_alert_exhibit_names_for_species )

   animal_viewing_alert_exhibit_options = AnimalCoordinator.get_animal_viewing_alert_exhibit_options(
      species=SPECIES )

   assert animal_viewing_alert_exhibit_options == [ EXHIBIT ]
   assert captured == {
      'today': DATE_2026_09_16,
      'species': SPECIES,
   }


def Test_GetAnimalInformation_TestProviderAnimal_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      AnimalInformationProvider,
      'fetch_animal_information',
      lambda _conn, *, species, exhibit: ANIMAL if species == SPECIES and exhibit == EXHIBIT else None )

   animal_information = AnimalCoordinator.get_animal_information( SPECIES, EXHIBIT )

   assert animal_information is ANIMAL


def Test_GetAnimalViewingScopes_TestProviderScopes_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      AnimalViewingScopeProvider,
      'fetch_animal_viewing_scopes',
      lambda _conn, *, species, exhibit: (
         [ AnimalViewingScope.from_enclosure_name( MALE_HERD ) ]
         if species == SPECIES and exhibit == EXHIBIT
         else [] ) )

   animal_viewing_scopes = AnimalCoordinator.get_animal_viewing_scopes( SPECIES, EXHIBIT )

   assert animal_viewing_scopes == [
      AnimalViewingScope.from_enclosure_name( MALE_HERD ),
   ]


def Test_GetOffDisplayViewingScopeOptions_TestProviderScopes_ExpectReturned(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   def fetch_off_display_viewing_scopes(
         _conn: Types.Connection,
         today: str,
         species: str,
         exhibit: str,
         for_season_only: bool ) -> list[ AnimalViewingScope ]:
      captured[ 'today' ] = today
      captured[ 'species' ] = species
      captured[ 'exhibit' ] = exhibit
      captured[ 'for_season_only' ] = for_season_only
      return [ AnimalViewingScope.from_enclosure_name( TestPlaces.enclosures.INDOOR ) ]

   monkeypatch.setattr(
      DateValues,
      'today_date_key',
      lambda: DATE_2026_09_16 )
   monkeypatch.setattr(
      AnimalOffDisplayViewingScopeProvider,
      'fetch_off_display_viewing_scopes',
      fetch_off_display_viewing_scopes )

   off_display_viewing_scope_options = AnimalCoordinator.get_off_display_viewing_scope_options(
      SPECIES,
      EXHIBIT,
      for_season_only=True )

   assert off_display_viewing_scope_options == [
      AnimalViewingScope.from_enclosure_name( TestPlaces.enclosures.INDOOR ),
   ]
   assert captured == {
      'today': DATE_2026_09_16,
      'species': SPECIES,
      'exhibit': EXHIBIT,
      'for_season_only': True,
   }


def Test_GetAnimalsViewableOnDay_TestProvidersAndBuilder_ExpectAnimals(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   animal_records = [ { 'species': SPECIES } ]
   filtered_records = [ { 'species': SPECIES, 'filtered': True } ]
   captured: dict[ str, Any ] = {}

   monkeypatch.setattr(
      AnimalViewabilityContextBuilder,
      'resolve',
      lambda **_kwargs: _ViewabilityContext() )
   monkeypatch.setattr(
      AnimalViewableOnDayProvider,
      'fetch_animals_viewable_on_day_records',
      lambda _conn, month, day, *, exhibits_to_include: (
         animal_records
         if month == 6 and day == 15 and exhibits_to_include == [ EXHIBIT ]
         else [] ) )
   monkeypatch.setattr(
      ItineraryAnimalRecordsFilterBuilder,
      'filter',
      lambda records: filtered_records if records is animal_records else [] )

   def build_viewable_animals_on_day(
         records: list[ Any ],
         *,
         target_date: date,
         temp: float,
         sigma: int,
         include_off_display_animals: bool,
         threshold: int | None ) -> list[ Animal ]:
      captured[ 'records' ] = records
      captured[ 'target_date' ] = target_date
      captured[ 'temp' ] = temp
      captured[ 'sigma' ] = sigma
      captured[ 'include_off_display_animals' ] = include_off_display_animals
      captured[ 'threshold' ] = threshold
      return [ ANIMAL ]

   monkeypatch.setattr(
      AnimalViewabilityBuilder,
      'build_viewable_animals_on_day',
      build_viewable_animals_on_day )

   animals = AnimalCoordinator.get_animals_viewable_on_day(
      day=VISIT_DAY,
      month=VISIT_MONTH,
      year=VISIT_YEAR,
      temp=22.0,
      include_off_display_animals=True,
      for_itinerary=True,
      threshold=5,
      exhibits_to_include=[ EXHIBIT ] )

   assert animals == [ ANIMAL ]
   assert captured[ 'records' ] is filtered_records
   assert captured[ 'target_date' ] == VISIT_DATE
   assert captured[ 'temp' ] == 22.0
   assert captured[ 'sigma' ] == 2
   assert captured[ 'include_off_display_animals' ] is True
   assert captured[ 'threshold' ] == 5


def Test_GetAnimalsMatchingQuery_TestBuilder_ExpectMatches(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   animals = [ ANIMAL ]

   monkeypatch.setattr(
      AnimalCoordinator,
      'get_animals_viewable_on_day',
      lambda **_kwargs: animals )
   monkeypatch.setattr(
      AnimalsMatchingQueryBuilder,
      'build',
      lambda rows, query: rows if query == QUERY else [] )

   animals_matching_query = AnimalCoordinator.get_animals_matching_query(
      query=QUERY,
      day=VISIT_DAY,
      month=VISIT_MONTH,
      year=VISIT_YEAR )

   assert animals_matching_query == animals


def Test_SetAnimalAsOffDisplay_TestBuilderAndProvider_ExpectDelegated(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   status = AnimalOffDisplayStatus(
      species=SPECIES,
      exhibit=EXHIBIT,
      viewing_scopes=[ AnimalViewingScope.from_enclosure_name( MALE_HERD ) ],
      start_date=START_DATE,
      end_date=END_DATE,
      message=MESSAGE,
      is_off_display_for_season=True,
      closure_update_title=None,
      closure_update_start=None )
   captured: dict[ str, Any ] = {}

   def build( **kwargs: Any ) -> AnimalOffDisplayStatus:
      captured[ 'build_is_off_display_for_season' ] = kwargs[ 'is_off_display_for_season' ]
      return status

   monkeypatch.setattr(
      AnimalOffDisplayStatusBuilder,
      'build',
      build )

   def save_animal_off_display_status(
         _conn: Types.Connection,
         *,
         species: str,
         exhibit: str,
         viewing_scopes: list[ AnimalViewingScope ],
         start_date: Types.DateInput,
         end_date: Types.DateInput,
         message: str,
         is_off_display_for_season: bool,
         closure_update_title: str | None,
         closure_update_start: Types.DateInput | None ) -> bool:
      captured[ 'args' ] = (
         species,
         exhibit,
         viewing_scopes,
         start_date,
         end_date,
         message,
         is_off_display_for_season,
         closure_update_title,
         closure_update_start )
      return True

   monkeypatch.setattr(
      AnimalStatusProvider,
      'save_animal_off_display_status',
      save_animal_off_display_status )

   result = AnimalCoordinator.set_animal_as_off_display(
      SPECIES,
      EXHIBIT,
      START_DATE,
      END_DATE,
      MESSAGE,
      viewing_scopes=[ AnimalViewingScope.from_enclosure_name( MALE_HERD ) ],
      is_off_display_for_season=True,
      closure_update_title=None,
      closure_update_start=None )

   assert result is True
   assert captured[ 'build_is_off_display_for_season' ] is True
   assert captured[ 'args' ] == (
      SPECIES,
      EXHIBIT,
      [ AnimalViewingScope.from_enclosure_name( MALE_HERD ) ],
      START_DATE,
      END_DATE,
      MESSAGE,
      True,
      None,
      None )


def Test_SetAnimalAsOffDisplay_TestClosureUpdate_ExpectFormDates(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, Any ] = {}

   def save_animal_off_display_status(
         _conn: Types.Connection,
         **kwargs: Any ) -> bool:
      captured[ 'args' ] = kwargs
      return True

   monkeypatch.setattr(
      AnimalStatusProvider,
      'save_animal_off_display_status',
      save_animal_off_display_status )

   result = AnimalCoordinator.set_animal_as_off_display(
      SPECIES,
      EXHIBIT,
      START_DATE,
      END_DATE,
      MESSAGE,
      viewing_scopes=[ AnimalViewingScope.from_enclosure_name( MALE_HERD ) ],
      is_off_display_for_season=False,
      closure_update_title=SAVANNA_RENO,
      closure_update_start=DATE_2026_11_01 )

   assert result is True
   assert captured[ 'args' ][ 'start_date' ] == START_DATE
   assert captured[ 'args' ][ 'end_date' ] == END_DATE
   assert captured[ 'args' ][ 'closure_update_title' ] == SAVANNA_RENO
   assert captured[ 'args' ][ 'closure_update_start' ] == DATE_2026_11_01


def Test_GetEnclosureOffDisplayMonths_TestProvider_ExpectDelegated(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   months = [
      EnclosureOffDisplayMonth(
         species=SPECIES,
         exhibit=EXHIBIT,
         until_month=4 ),
   ]

   monkeypatch.setattr(
      EnclosureOffDisplayMonthProvider,
      'fetch_off_display_months',
      lambda _conn: months )

   assert AnimalCoordinator.get_enclosure_off_display_months() == months


def Test_SetOffDisplayForSeasonUntil_TestAprilAfterSeason_ExpectNextApril(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   today = date( 2026, 11, 7 )
   scopes = [ AnimalViewingScope.from_enclosure_name( None ) ]
   captured: dict[ str, Any ] = {}

   monkeypatch.setattr(
      EnclosureOffDisplayMonthProvider,
      'fetch_until_month',
      lambda _conn, species, exhibit: 4 )
   monkeypatch.setattr(
      AnimalViewingScopeProvider,
      'fetch_animal_viewing_scopes',
      lambda _conn, species, exhibit: scopes )

   def set_animal_as_off_display( **kwargs: Any ) -> bool:
      captured[ 'args' ] = kwargs
      return True

   monkeypatch.setattr(
      AnimalCoordinator,
      'set_animal_as_off_display',
      set_animal_as_off_display )

   result = AnimalCoordinator.set_off_display_for_season_until(
      SPECIES,
      EXHIBIT,
      today )

   assert result is True
   assert captured[ 'args' ] == {
      'species': SPECIES,
      'exhibit': EXHIBIT,
      'start_date': today,
      'end_date': date( 2027, 4, 30 ),
      'message': '',
      'viewing_scopes': scopes,
      'is_off_display_for_season': True,
      'closure_update_title': None,
      'closure_update_start': None,
   }


def Test_SetOffDisplayForSeasonUntil_TestMissingMonth_ExpectRaises(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      EnclosureOffDisplayMonthProvider,
      'fetch_until_month',
      lambda _conn, species, exhibit: None )

   with pytest.raises( TypeError ):
      AnimalCoordinator.set_off_display_for_season_until(
         SPECIES,
         EXHIBIT,
         date( 2026, 11, 7 ) )


def Test_SetAnimalAsOnDisplay_TestProvider_ExpectDelegated(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, Any ] = {}

   def save_animal_on_display_status(
         _conn: Types.Connection,
         *,
         species: str,
         exhibit: str,
         viewing_scopes: list[ AnimalViewingScope ] ) -> bool:
      captured[ 'args' ] = ( species, exhibit, viewing_scopes )
      return True

   monkeypatch.setattr(
      AnimalStatusProvider,
      'save_animal_on_display_status',
      save_animal_on_display_status )

   result = AnimalCoordinator.set_animal_as_on_display(
      SPECIES,
      EXHIBIT,
      viewing_scopes=[ AnimalViewingScope.from_enclosure_name( FEMALE_HERD ) ] )

   assert result is True
   assert captured[ 'args' ] == (
      SPECIES,
      EXHIBIT,
      [ AnimalViewingScope.from_enclosure_name( FEMALE_HERD ) ] )


def Test_SetAnimalLimitedViewingSchedule_TestBuilderAndProvider_ExpectDelegated(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   schedule = AnimalLimitedViewingSchedule(
      species=SPECIES,
      exhibit=EXHIBIT,
      start_date=START_DATE,
      end_date=END_DATE,
      daily_start_time=DAILY_START,
      daily_end_time=DAILY_END,
      message=MESSAGE )
   captured: dict[ str, Any ] = {}

   monkeypatch.setattr(
      AnimalLimitedViewingScheduleBuilder,
      'build',
      lambda **_kwargs: schedule )

   def save_animal_limited_viewing_schedule(
         _conn: Types.Connection,
         *,
         species: str,
         exhibit: str,
         start_date: Types.DateInput,
         end_date: Types.DateInput,
         daily_start_time: str,
         daily_end_time: str,
         message: str ) -> bool:
      captured[ 'args' ] = (
         species,
         exhibit,
         start_date,
         end_date,
         daily_start_time,
         daily_end_time,
         message )
      return True

   monkeypatch.setattr(
      AnimalVisibilityScheduleProvider,
      'save_animal_limited_viewing_schedule',
      save_animal_limited_viewing_schedule )

   result = AnimalCoordinator.set_animal_limited_viewing_schedule(
      SPECIES,
      EXHIBIT,
      START_DATE,
      END_DATE,
      DAILY_START,
      DAILY_END,
      MESSAGE )

   assert result is True
   assert captured[ 'args' ] == (
      SPECIES,
      EXHIBIT,
      START_DATE,
      END_DATE,
      DAILY_START,
      DAILY_END,
      MESSAGE )


def Test_RemoveAnimalVisibilitySchedule_TestProvider_ExpectDelegated(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      AnimalVisibilityScheduleProvider,
      'delete_animal_visibility_schedule',
      lambda _conn, *, species, exhibit: species == SPECIES and exhibit == EXHIBIT )

   result = AnimalCoordinator.remove_animal_visibility_schedule( SPECIES, EXHIBIT )

   assert result is True


def Test_SetAnimalViewingAlert_TestBuilderAndProvider_ExpectDelegated(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   alert = AnimalViewingAlert(
      species=SPECIES,
      exhibit=EXHIBIT,
      start_date=START_DATE,
      end_date=END_DATE,
      message=MESSAGE )
   captured: dict[ str, Any ] = {}

   monkeypatch.setattr(
      AnimalViewingAlertBuilder,
      'build',
      lambda **_kwargs: alert )

   def save_animal_viewing_alert(
         _conn: Types.Connection,
         *,
         species: str,
         exhibit: str,
         alert_start_date: Types.DateInput,
         alert_end_date: Types.DateInput,
         message: str ) -> bool:
      captured[ 'args' ] = (
         species,
         exhibit,
         alert_start_date,
         alert_end_date,
         message )
      return True

   monkeypatch.setattr(
      AnimalViewingAlertProvider,
      'save_animal_viewing_alert',
      save_animal_viewing_alert )

   result = AnimalCoordinator.set_animal_viewing_alert(
      SPECIES,
      EXHIBIT,
      START_DATE,
      END_DATE,
      MESSAGE )

   assert result is True
   assert captured[ 'args' ] == (
      SPECIES,
      EXHIBIT,
      START_DATE,
      END_DATE,
      MESSAGE )


def Test_RemoveAnimalViewingAlert_TestProvider_ExpectDelegated(
      stub_request_connection: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      AnimalViewingAlertProvider,
      'delete_animal_viewing_alert',
      lambda _conn, *, species, exhibit: species == SPECIES and exhibit == EXHIBIT )

   result = AnimalCoordinator.remove_animal_viewing_alert( SPECIES, EXHIBIT )

   assert result is True


def Test_GetAnimalsForSavedItinerary_TestEmptySavedAnimals_ExpectEmpty() -> None:
   animals_for_saved_itinerary = AnimalCoordinator.get_animals_for_saved_itinerary(
      day=VISIT_DAY,
      month=VISIT_MONTH,
      year=VISIT_YEAR,
      saved_animals=[],
   )

   assert animals_for_saved_itinerary == []


def Test_GetAnimalsForSavedItinerary_TestSavedAnimals_ExpectBuilderFilteredAnimals(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   viewable_animals = [
      _animal( AFRICAN_PENGUIN, LION_EXHIBIT, enclosure_name=TestPlaces.enclosures.OUTDOOR ),
      _animal( LION_SPECIES, LION_EXHIBIT ),
      _animal( TestPlaces.animals.MASAI_GIRAFFE, LION_EXHIBIT ),
   ]
   captured: dict[ str, object ] = {}

   def get_animals_viewable_on_day( **kwargs: object ) -> list[ Animal ]:
      captured[ 'kwargs' ] = kwargs
      return viewable_animals

   monkeypatch.setattr(
      AnimalCoordinator,
      'get_animals_viewable_on_day',
      get_animals_viewable_on_day )

   saved_animals = [
      ItineraryAnimalRecord(
         species=AFRICAN_PENGUIN,
         exhibit=LION_EXHIBIT,
         enclosure_name=TestPlaces.enclosures.OUTDOOR,
         old_likelihood=None,
         new_likelihood=None ),
      ItineraryAnimalRecord(
         species=LION_SPECIES,
         exhibit=LION_EXHIBIT,
         old_likelihood=None,
         new_likelihood=None ),
   ]

   animals = AnimalCoordinator.get_animals_for_saved_itinerary(
      day=VISIT_DAY,
      month=VISIT_MONTH,
      year=VISIT_YEAR,
      saved_animals=saved_animals,
   )

   assert captured[ 'kwargs' ] == {
      'day': VISIT_DAY,
      'month': VISIT_MONTH,
      'year': VISIT_YEAR,
      'temp': None,
      'include_off_display_animals': True,
      'threshold': 0,
      'exhibits_to_include': [ LION_EXHIBIT ],
   }
   assert [ animal.species for animal in animals ] == [ LION_SPECIES, AFRICAN_PENGUIN ]
