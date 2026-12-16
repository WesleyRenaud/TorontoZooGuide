from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer import ScheduledEndpointVisitTimesSyncer
from api.models import Animal
from api.models import GuardiansTalk
from api.models import Itinerary
from api.models import ItineraryTransportation
from api.models import WildEncounter
from api.shared.calendar_dates import DateValues
from api.shared.duration_values import DurationValues
from api.shared.enums.position import Position
from api.shared.enums.transportation_name import TransportationName

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
TIME_11_00_AM = DateValues.display_time_string( time( 11, 0 ) )
TIME_11_08_AM = DateValues.display_time_string( time( 11, 8 ) )
TIME_11_40_AM = DateValues.display_time_string( time( 11, 40 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_6_00_PM = DateValues.display_time_string( time( 18, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )
TIME_9_38_AM = DateValues.display_time_string( time( 9, 38 ) )
TIME_9_45_AM = DateValues.display_time_string( time( 9, 45 ) )

VISIT_DATE = DateValues.date_key_string( date( 2026, 6, 15 ) )
ENTRANCE_TRAVEL_MINUTES = 10
ENTRANCE_TRAVEL_SECONDS = DurationValues.minutes_to_seconds( ENTRANCE_TRAVEL_MINUTES )
LION_START = DateValues.display_time_string( time( 10, 0 ) )
LION_DURATION_MINUTES = 8
LION_END = DateValues.add_minutes_to_time( LION_START, LION_DURATION_MINUTES )


def _time_minus_travel( schedule_time: str ) -> str:
   return DateValues.schedule_time_key_from_seconds(
      DateValues.time_value_in_seconds( schedule_time ) - ENTRANCE_TRAVEL_SECONDS )


def _time_plus_travel( schedule_time: str ) -> str:
   return DateValues.schedule_time_key_from_seconds(
      DateValues.time_value_in_seconds( schedule_time ) + ENTRANCE_TRAVEL_SECONDS )


def _fully_scheduled_lion_itinerary() -> Itinerary:
   return ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[
         Animal(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            start_time=LION_START,
            end_time=LION_END ),
      ],
      attractions=[],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=None,
      departure_time=None )


def _talk_only_itinerary(
      arrival_time: str | None = None,
      departure_time: str | None = None ) -> Itinerary:
   return ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[],
      attractions=[],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[
         GuardiansTalk(
            name='Turtle Talk',
            location=TestPlaces.exhibits.AMERICAS_PAVILION,
            x_coord=0,
            y_coord=0,
            start_time=LION_START,
            end_time=DateValues.display_time_string( time( 10, 15 ) ) ),
      ],
      wild_encounters=[],
      events=[],
      arrival_time=arrival_time,
      departure_time=departure_time )


def _wild_encounter_only_itinerary() -> Itinerary:
   return ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[],
      attractions=[],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[
         WildEncounter(
            name=TestPlaces.exhibits.AFRICAN_RAINFOREST,
            meeting_spot='Rainforest Gate',
            link='african-rainforest',
            x_coord=0,
            y_coord=0,
            start_time=DateValues.display_time_string( time( 15, 30 ) ),
            end_time=DateValues.display_time_string( time( 16, 15 ) ) ),
      ],
      events=[],
      arrival_time=None,
      departure_time=None )


def _two_animal_itinerary() -> Itinerary:
   return ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[
         Animal(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            start_time=LION_START,
            end_time=LION_END ),
         Animal(
            species=TestPlaces.animals.CHEETAH,
            exhibit=AFRICA_SAVANNA,
            start_time=TIME_11_00_AM,
            end_time=TIME_11_08_AM ),
      ],
      attractions=[],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=None,
      departure_time=None )


def _lion_at_eleven_itinerary() -> Itinerary:
   return ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[
         Animal(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            start_time=TIME_11_00_AM,
            end_time=TIME_11_08_AM ),
      ],
      attractions=[],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM )


def _partially_scheduled_itinerary() -> Itinerary:
   return ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[
         Animal(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            start_time=DateValues.display_time_string( time( 9, 23 ) ),
            end_time=DateValues.display_time_string( time( 9, 31 ) ) ),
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
      arrival_time=DateValues.display_time_string( time( 9, 15 ) ),
      departure_time=DateValues.display_time_string( time( 9, 35 ) ) )


def _morning_rescheduled_lion_itinerary() -> Itinerary:
   return ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[
         Animal(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            start_time=DateValues.display_time_string( time( 9, 40 ) ),
            end_time=DateValues.display_time_string( time( 9, 48 ) ) ),
      ],
      attractions=[],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=TIME_6_00_PM,
      departure_time=TIME_6_00_PM )


@pytest.fixture
def syncer_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   yield conn
   conn.close()


def Test_IsFullyScheduled_TestUnscheduledAnimal_ExpectFalse() -> None:
   itinerary = ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[
         Animal(
            species=AFRICAN_LION,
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

   result = ScheduledEndpointVisitTimesSyncer.is_fully_scheduled( itinerary )

   assert not result


def Test_IsFullyScheduled_TestFullyScheduledAnimal_ExpectTrue() -> None:
   result = ScheduledEndpointVisitTimesSyncer.is_fully_scheduled(
      _fully_scheduled_lion_itinerary() )

   assert result


def Test_IsFullyScheduled_TestPartialSchedule_ExpectFalse() -> None:
   result = ScheduledEndpointVisitTimesSyncer.is_fully_scheduled(
      _partially_scheduled_itinerary() )

   assert not result


def Test_IsFullyScheduled_TestEmptyDay_ExpectFalse() -> None:
   itinerary = ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[],
      attractions=[],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=None,
      departure_time=None )

   result = ScheduledEndpointVisitTimesSyncer.is_fully_scheduled( itinerary )

   assert not result


def Test_SeedIfComplete_TestUnscheduledAnimal_ExpectNoUpdate(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   updated: dict[ str, str | None ] = {}

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: updated.__setitem__( 'arrival_time', arrival_time ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: updated.__setitem__( 'departure_time', departure_time ) or True )

   itinerary = ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[
         Animal(
            species=AFRICAN_LION,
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

   ScheduledEndpointVisitTimesSyncer.seed_if_complete( syncer_conn, itinerary )

   assert updated == {}


def Test_SeedIfComplete_TestPartialSchedule_ExpectStaleDeparturePreserved(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   updated: dict[ str, str | None ] = {}

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: updated.__setitem__( 'arrival_time', arrival_time ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: updated.__setitem__( 'departure_time', departure_time ) or True )

   itinerary = _partially_scheduled_itinerary()

   ScheduledEndpointVisitTimesSyncer.seed_if_complete( syncer_conn, itinerary )

   assert updated == {}


def Test_SyncIfComplete_TestPartialSchedule_ExpectStaleDeparturePreserved(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   updated: dict[ str, str | None ] = {}

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: updated.__setitem__( 'arrival_time', arrival_time ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: updated.__setitem__( 'departure_time', departure_time ) or True )

   itinerary = _partially_scheduled_itinerary()

   ScheduledEndpointVisitTimesSyncer.sync_if_complete( syncer_conn, itinerary )

   assert updated == {}


def Test_SeedIfComplete_TestFullyScheduledAnimal_ExpectArrivalAndDeparture(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   updated: dict[ str, str | None ] = {}

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ScheduleItemTravelTimeCalculator.entrance_travel_seconds_to_earliest_item',
      lambda itinerary: ENTRANCE_TRAVEL_SECONDS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ScheduleItemTravelTimeCalculator.entrance_travel_seconds_from_latest_item',
      lambda itinerary: ENTRANCE_TRAVEL_SECONDS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: updated.__setitem__( 'arrival_time', arrival_time ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: updated.__setitem__( 'departure_time', departure_time ) or True )

   ScheduledEndpointVisitTimesSyncer.seed_if_complete(
      syncer_conn,
      _fully_scheduled_lion_itinerary() )

   assert updated == {
      'arrival_time': _time_minus_travel( LION_START ),
      'departure_time': _time_plus_travel( LION_END ),
   }


def Test_SeedIfComplete_TestTalkOnlyItinerary_ExpectArrivalAndDeparture(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   updated: dict[ str, str | None ] = {}

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ScheduleItemTravelTimeCalculator.entrance_travel_seconds_to_earliest_item',
      lambda itinerary: ENTRANCE_TRAVEL_SECONDS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ScheduleItemTravelTimeCalculator.entrance_travel_seconds_from_latest_item',
      lambda itinerary: ENTRANCE_TRAVEL_SECONDS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: updated.__setitem__( 'arrival_time', arrival_time ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: updated.__setitem__( 'departure_time', departure_time ) or True )

   itinerary = _talk_only_itinerary()
   talk = itinerary.guardians_talks[ Position.FIRST ]

   ScheduledEndpointVisitTimesSyncer.seed_if_complete( syncer_conn, itinerary )

   assert updated == {
      'arrival_time': _time_minus_travel( talk.start_time ),
      'departure_time': _time_plus_travel( talk.end_time ),
   }


def Test_SeedIfComplete_TestGuestTimesSet_ExpectNoUpdate(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   updated: dict[ str, str | None ] = {}

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: updated.__setitem__( 'arrival_time', arrival_time ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: updated.__setitem__( 'departure_time', departure_time ) or True )

   itinerary = _talk_only_itinerary( arrival_time=TIME_9_45_AM, departure_time=DateValues.display_time_string( time( 14, 0 ) ) )

   ScheduledEndpointVisitTimesSyncer.seed_if_complete( syncer_conn, itinerary )

   assert updated == {}


def Test_SeedIfComplete_TestOnlyArrivalSet_ExpectDepartureFilled(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   updated: dict[ str, str | None ] = {}

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ScheduleItemTravelTimeCalculator.entrance_travel_seconds_from_latest_item',
      lambda itinerary: ENTRANCE_TRAVEL_SECONDS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: updated.__setitem__( 'arrival_time', arrival_time ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: updated.__setitem__( 'departure_time', departure_time ) or True )

   itinerary = _talk_only_itinerary( arrival_time=TIME_9_45_AM )
   talk = itinerary.guardians_talks[ Position.FIRST ]

   ScheduledEndpointVisitTimesSyncer.seed_if_complete( syncer_conn, itinerary )

   assert updated == { 'departure_time': _time_plus_travel( talk.end_time ) }


def Test_ClearIfBecameIncomplete_TestLosesSchedule_ExpectTimesCleared(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   cleared: list[ str ] = []

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: cleared.append( 'arrival' ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: cleared.append( 'departure' ) or True )

   previous_itinerary = ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[
         Animal(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            start_time=LION_START,
            end_time=LION_END ),
      ],
      attractions=[],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=_time_minus_travel( LION_START ),
      departure_time=_time_plus_travel( LION_END ) )
   current_itinerary = ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[
         Animal(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA ),
      ],
      attractions=[],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=_time_minus_travel( LION_START ),
      departure_time=_time_plus_travel( LION_END ) )

   ScheduledEndpointVisitTimesSyncer.clear_if_became_incomplete(
      syncer_conn,
      previous_itinerary=previous_itinerary,
      current_itinerary=current_itinerary )

   assert cleared == [ 'arrival', 'departure' ]


def Test_SeedIfComplete_TestWildEncounterOnly_ExpectArrivalAndDeparture(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   updated: dict[ str, str | None ] = {}

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ScheduleItemTravelTimeCalculator.entrance_travel_seconds_to_earliest_item',
      lambda itinerary: ENTRANCE_TRAVEL_SECONDS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ScheduleItemTravelTimeCalculator.entrance_travel_seconds_from_latest_item',
      lambda itinerary: ENTRANCE_TRAVEL_SECONDS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: updated.__setitem__( 'arrival_time', arrival_time ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: updated.__setitem__( 'departure_time', departure_time ) or True )

   itinerary = _wild_encounter_only_itinerary()
   encounter = itinerary.wild_encounters[ Position.FIRST ]

   ScheduledEndpointVisitTimesSyncer.seed_if_complete( syncer_conn, itinerary )

   assert updated == {
      'arrival_time': _time_minus_travel( encounter.start_time ),
      'departure_time': _time_plus_travel( encounter.end_time ),
   }


def Test_SeedIfComplete_TestTwoAnimals_ExpectDepartureFromLatestEnd(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   updated: dict[ str, str | None ] = {}

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ScheduleItemTravelTimeCalculator.entrance_travel_seconds_to_earliest_item',
      lambda itinerary: ENTRANCE_TRAVEL_SECONDS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ScheduleItemTravelTimeCalculator.entrance_travel_seconds_from_latest_item',
      lambda itinerary: ENTRANCE_TRAVEL_SECONDS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: updated.__setitem__( 'arrival_time', arrival_time ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: updated.__setitem__( 'departure_time', departure_time ) or True )

   itinerary = _two_animal_itinerary()
   lion = itinerary.animals[ Position.FIRST ]
   cheetah = itinerary.animals[ Position.SECOND ]

   ScheduledEndpointVisitTimesSyncer.seed_if_complete( syncer_conn, itinerary )

   assert updated == {
      'arrival_time': _time_minus_travel( lion.start_time ),
      'departure_time': _time_plus_travel( cheetah.end_time ),
   }


def Test_SyncIfComplete_TestLionAtEleven_ExpectArrivalFromEarliestStart(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   updated: dict[ str, str | None ] = {}

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ScheduleItemTravelTimeCalculator.entrance_travel_seconds_to_earliest_item',
      lambda itinerary: ENTRANCE_TRAVEL_SECONDS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ScheduleItemTravelTimeCalculator.entrance_travel_seconds_from_latest_item',
      lambda itinerary: ENTRANCE_TRAVEL_SECONDS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: updated.__setitem__( 'arrival_time', arrival_time ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: updated.__setitem__( 'departure_time', departure_time ) or True )

   itinerary = _lion_at_eleven_itinerary()
   lion = itinerary.animals[ Position.FIRST ]

   ScheduledEndpointVisitTimesSyncer.sync_if_complete( syncer_conn, itinerary )

   assert updated[ 'arrival_time' ] == _time_minus_travel( lion.start_time )
   assert updated[ 'departure_time' ] == _time_plus_travel( lion.end_time )


def Test_SyncIfComplete_TestMorningRescheduledLion_ExpectDepartureFromEndPlusTravel(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   updated: dict[ str, str | None ] = {}

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ScheduleItemTravelTimeCalculator.entrance_travel_seconds_to_earliest_item',
      lambda itinerary: ENTRANCE_TRAVEL_SECONDS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ScheduleItemTravelTimeCalculator.entrance_travel_seconds_from_latest_item',
      lambda itinerary: ENTRANCE_TRAVEL_SECONDS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: updated.__setitem__( 'arrival_time', arrival_time ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: updated.__setitem__( 'departure_time', departure_time ) or True )

   itinerary = _morning_rescheduled_lion_itinerary()
   lion = itinerary.animals[ Position.FIRST ]

   ScheduledEndpointVisitTimesSyncer.sync_if_complete( syncer_conn, itinerary )

   assert updated == {
      'arrival_time': _time_minus_travel( lion.start_time ),
      'departure_time': _time_plus_travel( lion.end_time ),
   }


def Test_SyncIfComplete_TestGuestDepartureSet_ExpectDepartureFromLatestAnimalEnd(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   updated: dict[ str, str | None ] = {}

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ScheduleItemTravelTimeCalculator.entrance_travel_seconds_to_earliest_item',
      lambda itinerary: ENTRANCE_TRAVEL_SECONDS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ScheduleItemTravelTimeCalculator.entrance_travel_seconds_from_latest_item',
      lambda itinerary: ENTRANCE_TRAVEL_SECONDS )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: updated.__setitem__( 'arrival_time', arrival_time ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: updated.__setitem__( 'departure_time', departure_time ) or True )

   itinerary = ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[
         Animal(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            start_time=TIME_9_38_AM,
            end_time=DateValues.add_minutes_to_time( TIME_9_38_AM, LION_DURATION_MINUTES ) ),
      ],
      attractions=[],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM )
   lion = itinerary.animals[ Position.FIRST ]

   ScheduledEndpointVisitTimesSyncer.sync_if_complete( syncer_conn, itinerary )

   assert updated == {
      'arrival_time': _time_minus_travel( lion.start_time ),
      'departure_time': _time_plus_travel( lion.end_time ),
   }


def Test_ClearIfBecameIncomplete_TestZoomobileUnscheduledAnimalRemains_ExpectVisitTimesCleared(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   cleared: list[ str ] = []

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: cleared.append( 'arrival' ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: cleared.append( 'departure' ) or True )

   previous_itinerary = ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[
         Animal(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            start_time=LION_START,
            end_time=LION_END ),
      ],
      attractions=[],
      transportations=[
         ItineraryTransportation(
            name=TransportationName.ZOOMOBILE,
            added_as_attraction=True,
            start_time=TIME_11_00_AM,
            end_time=DateValues.display_time_string( time( 11, 30 ) ) ),
      ],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=_time_minus_travel( LION_START ),
      departure_time=TIME_11_40_AM )
   current_itinerary = ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[
         Animal(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            start_time=LION_START,
            end_time=LION_END ),
      ],
      attractions=[],
      transportations=[
         ItineraryTransportation(
            name=TransportationName.ZOOMOBILE,
            added_as_attraction=True ),
      ],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=_time_minus_travel( LION_START ),
      departure_time=TIME_11_40_AM )

   ScheduledEndpointVisitTimesSyncer.clear_if_became_incomplete(
      syncer_conn,
      previous_itinerary=previous_itinerary,
      current_itinerary=current_itinerary )

   assert cleared == [ 'arrival', 'departure' ]
   assert current_itinerary.animals[ Position.FIRST ].start_time == LION_START


def Test_ClearIfBecameIncomplete_TestNoPreviousItinerary_ExpectNoClear(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   cleared: list[ str ] = []

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: cleared.append( 'arrival' ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: cleared.append( 'departure' ) or True )

   ScheduledEndpointVisitTimesSyncer.clear_if_became_incomplete(
      syncer_conn,
      previous_itinerary=None,
      current_itinerary=_fully_scheduled_lion_itinerary() )

   assert cleared == []


def Test_ClearIfBecameIncomplete_TestPreviousIncomplete_ExpectNoClear(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   cleared: list[ str ] = []

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: cleared.append( 'arrival' ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: cleared.append( 'departure' ) or True )

   previous_itinerary = ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[
         Animal(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA ),
      ],
      attractions=[],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=_time_minus_travel( LION_START ),
      departure_time=_time_plus_travel( LION_END ) )

   ScheduledEndpointVisitTimesSyncer.clear_if_became_incomplete(
      syncer_conn,
      previous_itinerary=previous_itinerary,
      current_itinerary=_fully_scheduled_lion_itinerary() )

   assert cleared == []


def Test_ClearIfBecameIncomplete_TestLastTalkDropped_ExpectNoClear(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   cleared: list[ str ] = []

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: cleared.append( 'arrival' ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: cleared.append( 'departure' ) or True )

   current_itinerary = ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=[],
      attractions=[],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=TIME_11_00_AM,
      departure_time=DateValues.display_time_string( time( 13, 0 ) ) )

   ScheduledEndpointVisitTimesSyncer.clear_if_became_incomplete(
      syncer_conn,
      previous_itinerary=_talk_only_itinerary(
         arrival_time=DateValues.display_time_string( time( 9, 50 ) ),
         departure_time=DateValues.display_time_string( time( 10, 25 ) ) ),
      current_itinerary=current_itinerary )

   assert cleared == []


def Test_ClearIfBecameIncomplete_TestStillFullyScheduled_ExpectNoClear(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   cleared: list[ str ] = []

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: cleared.append( 'arrival' ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: cleared.append( 'departure' ) or True )

   itinerary = _fully_scheduled_lion_itinerary()

   ScheduledEndpointVisitTimesSyncer.clear_if_became_incomplete(
      syncer_conn,
      previous_itinerary=itinerary,
      current_itinerary=itinerary )

   assert cleared == []


def Test_SeedIfComplete_TestMissingLatestEndSeconds_ExpectNoUpdate(
      syncer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   updated: dict[ str, str | None ] = {}

   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.TimeBlockBuilder.latest_end_seconds',
      lambda itinerary: None )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_arrival_time',
      lambda conn, arrival_time: updated.__setitem__( 'arrival_time', arrival_time ) or True )
   monkeypatch.setattr(
      'api.itinerary.scheduling.scheduled_endpoint_visit_times_syncer.ItineraryTimeProvider.set_itinerary_departure_time',
      lambda conn, departure_time: updated.__setitem__( 'departure_time', departure_time ) or True )

   ScheduledEndpointVisitTimesSyncer.seed_if_complete(
      syncer_conn,
      _fully_scheduled_lion_itinerary() )

   assert updated == {}
