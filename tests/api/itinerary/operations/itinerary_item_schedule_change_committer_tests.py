from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from datetime import time
import sqlite3
from typing import NamedTuple

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.attraction_schedule_item_key import AttractionScheduleItemKey
from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_attraction_record import ItineraryAttractionRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.guardians_talk_schedule_item_key import GuardiansTalkScheduleItemKey
from api.itinerary.operations.itinerary_item_schedule_change_committer import ItineraryItemScheduleChangeCommitter
from api.itinerary.operations.itinerary_item_unscheduler import ItineraryItemUnscheduler
from api.itinerary.results.itinerary_save_result import ItinerarySaveResult
from api.itinerary.scheduling.bulk.guardians_talk_animal_coverer import GuardiansTalkAnimalCoverer
from api.itinerary.scheduling.core.time_block import TimeBlock
from api.itinerary.scheduling.items.itinerary_save_result_builder import ItinerarySaveResultBuilder
from api.itinerary.scheduling.unscheduling.guest_schedule_shift_applier import GuestScheduleShiftApplier
from api.models import Animal, Attraction, Itinerary
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryErrorType, Position
from api.walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
AUSTRALASIA_OUTDOOR = TestPlaces.exhibits.AUSTRALASIA_OUTDOOR
DATE_2026_06_15 = DateValues.date_key_string( date( 2026, 6, 15 ) )
DATE_2026_06_20 = DateValues.date_key_string( date( 2026, 6, 20 ) )
KANGAROO_WALK_THRU = TestPlaces.attractions.KANGAROO_WALK_THRU
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_10_15_AM = DateValues.display_time_string( time( 10, 15 ) )
TIME_10_30_AM = DateValues.display_time_string( time( 10, 30 ) )
TIME_10_45_AM = DateValues.display_time_string( time( 10, 45 ) )
TIME_11_00_AM = DateValues.display_time_string( time( 11, 0 ) )
TIME_11_30_AM = DateValues.display_time_string( time( 11, 30 ) )
TIME_12_00_PM = DateValues.display_time_string( time( 12, 0 ) )
TIME_9_50_AM = DateValues.display_time_string( time( 9, 50 ) )
WESTERN_GREY_KANGAROO = TestPlaces.animals.WESTERN_GREY_KANGAROO

class ClearedLabels( NamedTuple ):
   cleared: list[ str ]
   expected: list[ str ]


@dataclass
class _RestoredGuestScheduleState:
   replacement_end_seconds: int | None = None
   animals: list[ object ] = field( default_factory=list )


CHEETAH_KEY = ViewingSpotNameKey(
   species=TestPlaces.animals.CHEETAH,
   exhibit=AFRICA_SAVANNA,
)

KANGAROO_WALK_THRU_KEY = AttractionScheduleItemKey(
   name=KANGAROO_WALK_THRU,
)

ZEBRA_TALK_KEY = GuardiansTalkScheduleItemKey(
   name=TestPlaces.animals.GREVYS_ZEBRA,
   start_time=DateValues.display_time_string( time( 14, 0 ) ),
)

FULLY_SCHEDULED_ITINERARY = ItineraryBuilder.build(
   date=DATE_2026_06_15,
   selected_exhibits=[],
   animals=[
      Animal(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         start_time=TIME_10_00_AM,
         end_time=TIME_10_15_AM ),
      Animal(
         species=TestPlaces.animals.CHEETAH,
         exhibit=AFRICA_SAVANNA,
         start_time=TIME_10_30_AM,
         end_time=TIME_10_45_AM ),
   ],
   attractions=[],
   transportations=[],
   transportation_stations=[],
   guardians_talks=[],
   wild_encounters=[],
   events=[],
   arrival_time=TIME_9_50_AM,
   departure_time=TIME_11_00_AM )

INCOMPLETE_ITINERARY = ItineraryBuilder.build(
   date=DATE_2026_06_15,
   selected_exhibits=[],
   animals=[
      Animal(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         start_time=TIME_10_00_AM,
         end_time=TIME_10_15_AM ),
      Animal(
         species=TestPlaces.animals.CHEETAH,
         exhibit=AFRICA_SAVANNA ),
   ],
   attractions=[],
   transportations=[],
   transportation_stations=[],
   guardians_talks=[],
   wild_encounters=[],
   events=[],
   arrival_time=None,
   departure_time=None )

COVERING_ATTRACTION_SCHEDULED_ITINERARY = ItineraryBuilder.build(
   date=DATE_2026_06_20,
   selected_exhibits=[],
   animals=[
      Animal(
         species=WESTERN_GREY_KANGAROO,
         exhibit=AUSTRALASIA_OUTDOOR,
         start_time=TIME_11_00_AM,
         end_time=TIME_11_30_AM,
         covered_by_talk=True ),
   ],
   attractions=[
      Attraction(
         name=KANGAROO_WALK_THRU,
         free_with_admission=0,
         start_time=TIME_11_00_AM,
         end_time=TIME_11_30_AM ),
   ],
   transportations=[],
   transportation_stations=[],
   guardians_talks=[],
   wild_encounters=[],
   events=[],
   arrival_time=TIME_10_45_AM,
   departure_time=TIME_12_00_PM )

COVERING_ATTRACTION_INCOMPLETE_ITINERARY = ItineraryBuilder.build(
   date=DATE_2026_06_20,
   selected_exhibits=[],
   animals=[
      Animal(
         species=WESTERN_GREY_KANGAROO,
         exhibit=AUSTRALASIA_OUTDOOR,
         start_time=TIME_11_00_AM,
         end_time=DateValues.display_time_string( time( 11, 5 ) ) ),
   ],
   attractions=[
      Attraction(
         name=KANGAROO_WALK_THRU,
         free_with_admission=0 ),
   ],
   transportations=[],
   transportation_stations=[],
   guardians_talks=[],
   wild_encounters=[],
   events=[],
   arrival_time=None,
   departure_time=None )

SUCCESS_RESULT = ItinerarySaveResult(
   status=ItineraryErrorType.SUCCESS,
   reasons=[],
   itinerary=ItineraryBuilder.empty() )


def _stub_commit_success(
      monkeypatch: pytest.MonkeyPatch,
      *,
      saved_itinerary: SavedItinerary,
      build_calls: list[ Itinerary ] ) -> ClearedLabels:
   cleared_label = 'cleared'
   expected_cleared = [ cleared_label ]
   cleared: list[ str ] = []
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_schedule_change_committer.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: saved_itinerary )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_schedule_change_committer.ItineraryBuilder.build_current',
      lambda saved_itinerary, **context: build_calls.pop( 0 ) )
   monkeypatch.setattr(
      ItineraryItemUnscheduler,
      'apply',
      lambda cur, schedule_item_key: None )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_schedule_change_committer.ScheduledEndpointVisitTimesSyncer.sync_if_complete',
      lambda conn, itinerary: None )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_schedule_change_committer.ScheduledEndpointVisitTimesSyncer.clear_if_became_incomplete',
      lambda conn, *, previous_itinerary, current_itinerary: cleared.append( cleared_label ) )
   monkeypatch.setattr(
      ItinerarySaveResultBuilder,
      'persist_walk_route',
      lambda conn, **context: None )
   monkeypatch.setattr(
      ItinerarySaveResultBuilder,
      'success_result',
      lambda conn, **context: SUCCESS_RESULT )
   return ClearedLabels( cleared, expected_cleared )


@pytest.fixture
def committer_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   yield conn
   conn.close()


def Test_Commit_TestUnscheduleMiddleAnimal_ExpectVisitTimesCleared(
      committer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   saved_itinerary = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=TIME_9_50_AM,
      departure_time=TIME_11_00_AM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            start_time=TIME_10_00_AM,
            end_time=TIME_10_15_AM,
         ),
         ItineraryAnimalRecord(
            species=CHEETAH_KEY.species,
            exhibit=CHEETAH_KEY.exhibit,
            start_time=TIME_10_30_AM,
            end_time=TIME_10_45_AM,
         ),
      ],
   )
   build_calls = [ FULLY_SCHEDULED_ITINERARY, INCOMPLETE_ITINERARY, INCOMPLETE_ITINERARY ]
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_schedule_change_committer.GuestScheduleShiftApplier.apply_for_unschedule',
      lambda *args, **kwargs: None )
   cleared, expected_cleared = _stub_commit_success(
      monkeypatch,
      saved_itinerary=saved_itinerary,
      build_calls=build_calls )

   result = ItineraryItemScheduleChangeCommitter.commit(
      committer_conn,
      CHEETAH_KEY,
      ItineraryItemUnscheduler.apply )

   assert result.status == SUCCESS_RESULT.status
   assert cleared == expected_cleared


def Test_Commit_TestUnscheduleCoveringAttraction_ExpectVisitTimesCleared(
      committer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   kangaroo = COVERING_ATTRACTION_INCOMPLETE_ITINERARY.animals[ Position.FIRST ]
   saved_itinerary = SavedItinerary(
      date_value=DATE_2026_06_20,
      arrival_time=TIME_10_45_AM,
      departure_time=TIME_12_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=WESTERN_GREY_KANGAROO,
            exhibit=AUSTRALASIA_OUTDOOR,
            start_time=TIME_11_00_AM,
            end_time=TIME_11_30_AM,
            covered_by_talk=True,
         ),
      ],
      attraction_rows=[
         ItineraryAttractionRecord(
            attraction=KANGAROO_WALK_THRU_KEY.name,
            old_likelihood=None,
            new_likelihood=None,
            start_time=TIME_11_00_AM,
            end_time=TIME_11_30_AM,
         ),
      ],
   )
   build_calls = [
      COVERING_ATTRACTION_SCHEDULED_ITINERARY,
      COVERING_ATTRACTION_INCOMPLETE_ITINERARY,
      COVERING_ATTRACTION_INCOMPLETE_ITINERARY,
   ]
   restored = _RestoredGuestScheduleState(
      replacement_end_seconds=DateValues.time_value_in_seconds( kangaroo.end_time ) )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_schedule_change_committer.AttractionAnimalCoverer.restore_after_removed',
      lambda *args, **kwargs: restored )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_schedule_change_committer.GuestScheduleShiftApplier.shift_items_after_unschedule',
      lambda *args, **kwargs: None )
   cleared, expected_cleared = _stub_commit_success(
      monkeypatch,
      saved_itinerary=saved_itinerary,
      build_calls=build_calls )

   result = ItineraryItemScheduleChangeCommitter.commit(
      committer_conn,
      KANGAROO_WALK_THRU_KEY,
      ItineraryItemUnscheduler.apply )

   assert result.status == SUCCESS_RESULT.status
   assert cleared == expected_cleared


def Test_Commit_TestUnscheduleGuardiansTalk_ExpectCoveredAnimalsRestored(
      committer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   zebra_row = ItineraryAnimalRecord(
      species=ZEBRA_TALK_KEY.name,
      exhibit=AFRICA_SAVANNA,
      start_time=ZEBRA_TALK_KEY.start_time,
      end_time=DateValues.display_time_string( time( 14, 30 ) ),
      covered_by_talk=True,
   )
   saved_itinerary = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=DateValues.display_time_string( time( 9, 30 ) ),
      departure_time=DateValues.display_time_string( time( 17, 0 ) ),
      guardians_talk_rows=[],
      animal_rows=[ zebra_row ],
   )
   removed_block = TimeBlock(
      start_seconds=DateValues.time_value_in_seconds( zebra_row.start_time ),
      end_seconds=DateValues.time_value_in_seconds( zebra_row.end_time ) )
   restored = _RestoredGuestScheduleState()
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_schedule_change_committer.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: saved_itinerary )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_schedule_change_committer.ItineraryBuilder.build_current',
      lambda saved_itinerary, **context: ItineraryBuilder.empty() )
   monkeypatch.setattr(
      GuestScheduleShiftApplier,
      'resolve_unscheduled_item_time_block',
      lambda saved_itinerary, schedule_item_key: removed_block )
   monkeypatch.setattr(
      GuardiansTalkAnimalCoverer,
      'restore_after_removed',
      lambda cur, conn, *, talk_name, talk_block, animal_rows, enclosure_name=None: restored )
   monkeypatch.setattr(
      GuestScheduleShiftApplier,
      'apply_for_unschedule',
      lambda *args, **kwargs: None )
   monkeypatch.setattr(
      ItineraryItemUnscheduler,
      'apply',
      lambda cur, schedule_item_key: None )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_schedule_change_committer.ScheduledEndpointVisitTimesSyncer.sync_if_complete',
      lambda conn, itinerary: None )
   monkeypatch.setattr(
      'api.itinerary.operations.itinerary_item_schedule_change_committer.ScheduledEndpointVisitTimesSyncer.clear_if_became_incomplete',
      lambda conn, *, previous_itinerary, current_itinerary: None )
   monkeypatch.setattr(
      ItinerarySaveResultBuilder,
      'persist_walk_route',
      lambda conn, **context: None )
   monkeypatch.setattr(
      ItinerarySaveResultBuilder,
      'success_result',
      lambda conn, **context: SUCCESS_RESULT )

   result = ItineraryItemScheduleChangeCommitter.commit(
      committer_conn,
      ZEBRA_TALK_KEY,
      ItineraryItemUnscheduler.apply )

   assert result.status == SUCCESS_RESULT.status
