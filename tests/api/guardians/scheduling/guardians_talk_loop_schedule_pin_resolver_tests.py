from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces
import pytest

from api.guardians.data_access.guardians_talk_animal_provider import GuardiansTalkAnimalProvider
from api.guardians.data_access.guardians_talk_animal_record import GuardiansTalkAnimalRecord
from api.guardians.scheduling.guardians_talk_loop_schedule_pin_resolver import GuardiansTalkLoopSchedulePinResolver
from api.itinerary.routing.itinerary_stop import ItineraryStop
from api.models import GuardiansTalk
from api.shared.date_values import DateValues
from api.shared.enums import ScheduleItemKind
from api.walk_graph.domain.master_route_loop import MasterRouteLoop
from api.walk_graph.domain.master_route_loop import ONE_WAY_LOOP_TRAVERSAL
from api.walk_graph.domain.viewing_spot_reference import ViewingSpotReference
from api.walk_graph.master_route_provider import MasterRouteProvider

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICAN_PENGUIN = TestPlaces.animals.AFRICAN_PENGUIN
AFRICAN_RAINFOREST_PAVILION = TestPlaces.exhibits.AFRICAN_RAINFOREST_PAVILION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
AMERICAS_PAVILION = TestPlaces.exhibits.AMERICAS_PAVILION
NORTH_AMERICAN_RIVER_OTTER = 'North American River Otter'
NOT_ON_MASTER_ROUTE = 'Not On Master Route'
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_10_30_AM = DateValues.display_time_string( time( 10, 30 ) )
TIME_11_00_AM = DateValues.display_time_string( time( 11, 0 ) )
TIME_11_30_AM = DateValues.display_time_string( time( 11, 30 ) )
TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )
TIME_2_30_PM = DateValues.display_time_string( time( 14, 30 ) )
WESTERN_LOWLAND_GORILLA = TestPlaces.animals.WESTERN_LOWLAND_GORILLA

AFRICA_LOOP = MasterRouteLoop(
   loop_id='africa_savanna_canadian_domain',
   name=AFRICA_SAVANNA,
   traversal=ONE_WAY_LOOP_TRAVERSAL,
   viewing_spots=[
      ViewingSpotReference(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         name=None ),
      ViewingSpotReference(
         species=AFRICAN_PENGUIN,
         exhibit=AFRICA_SAVANNA,
         name=TestPlaces.enclosures.OUTDOOR ),
      ViewingSpotReference(
         species=AFRICAN_PENGUIN,
         exhibit=AFRICA_SAVANNA,
         name=TestPlaces.enclosures.INDOOR ),
   ],
)

RAINFOREST_LOOP = MasterRouteLoop(
   loop_id='african_rainforest_giraffe',
   name=TestPlaces.exhibits.AFRICAN_RAINFOREST,
   traversal=ONE_WAY_LOOP_TRAVERSAL,
   viewing_spots=[
      ViewingSpotReference(
         species=WESTERN_LOWLAND_GORILLA,
         exhibit=AFRICAN_RAINFOREST_PAVILION,
         name=TestPlaces.enclosures.INDOOR ),
   ],
)

AMERICAS_LOOP = MasterRouteLoop(
   loop_id='americas_pavilion',
   name=AMERICAS_PAVILION,
   traversal=ONE_WAY_LOOP_TRAVERSAL,
   viewing_spots=[
      *[
         ViewingSpotReference(
            species=f'Placeholder { index }',
            exhibit=AMERICAS_PAVILION,
            name=None )
         for index in range( 3 )
      ],
      ViewingSpotReference(
         species=NORTH_AMERICAN_RIVER_OTTER,
         exhibit=AMERICAS_PAVILION,
         name=TestPlaces.enclosures.OUTDOOR ),
      *[
         ViewingSpotReference(
            species=f'Placeholder { index }',
            exhibit=AMERICAS_PAVILION,
            name=None )
         for index in range( 3, 10 )
      ],
      ViewingSpotReference(
         species=NORTH_AMERICAN_RIVER_OTTER,
         exhibit=AMERICAS_PAVILION,
         name=TestPlaces.enclosures.INDOOR ),
      ViewingSpotReference(
         species='American Alligator',
         exhibit=AMERICAS_PAVILION,
         name=None ),
   ],
)

LOOPS_BY_ID = {
   'africa_savanna_canadian_domain': AFRICA_LOOP,
   'african_rainforest_giraffe': RAINFOREST_LOOP,
   'americas_pavilion': AMERICAS_LOOP,
}

ANIMAL_LINKS_BY_TALK = {
   AFRICAN_PENGUIN: [
      GuardiansTalkAnimalRecord(
         talk_name=AFRICAN_PENGUIN,
         location=AFRICA_SAVANNA,
         species=AFRICAN_PENGUIN,
         exhibit=AFRICA_SAVANNA,
         enclosure_name=TestPlaces.enclosures.OUTDOOR,
      ),
   ],
   WESTERN_LOWLAND_GORILLA: [
      GuardiansTalkAnimalRecord(
         talk_name=WESTERN_LOWLAND_GORILLA,
         location=AFRICAN_RAINFOREST_PAVILION,
         species=WESTERN_LOWLAND_GORILLA,
         exhibit=AFRICAN_RAINFOREST_PAVILION,
         enclosure_name=TestPlaces.enclosures.INDOOR,
      ),
   ],
   AFRICAN_LION: [
      GuardiansTalkAnimalRecord(
         talk_name=AFRICAN_LION,
         location=AFRICA_SAVANNA,
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
      ),
   ],
   NORTH_AMERICAN_RIVER_OTTER: [
      GuardiansTalkAnimalRecord(
         talk_name=NORTH_AMERICAN_RIVER_OTTER,
         location=AMERICAS_PAVILION,
         species=NORTH_AMERICAN_RIVER_OTTER,
         exhibit=AMERICAS_PAVILION,
         enclosure_name=TestPlaces.enclosures.INDOOR,
      ),
   ],
}


def _itinerary_stop( *, item_key: str ) -> ItineraryStop:
   return ItineraryStop(
      schedule_item_kind=ScheduleItemKind.GUARDIANS_TALK,
      item_key=item_key,
      walk_node_ids=( 'v-0436', ),
      is_fixed_time=True,
      start_time=TIME_10_00_AM,
      end_time=TIME_10_30_AM )


@pytest.fixture
def stub_guardians_talk_loop_schedule_pin_resolver(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      MasterRouteProvider,
      'loops_by_id',
      lambda: LOOPS_BY_ID )
   monkeypatch.setattr(
      GuardiansTalkAnimalProvider,
      'fetch_animal_links',
      lambda conn, talk_name, **_kwargs: ANIMAL_LINKS_BY_TALK.get( talk_name, [] ) )


def Test_Resolve_TestUnmappedTalk_ExpectNone(
      stub_guardians_talk_loop_schedule_pin_resolver: None ) -> None:
   guardians_talk = GuardiansTalk(
      name=NOT_ON_MASTER_ROUTE,
      location='Nowhere',
      x_coord=0.0,
      y_coord=0.0,
      start_time=TIME_10_00_AM,
      end_time=TIME_10_30_AM )

   result = GuardiansTalkLoopSchedulePinResolver.resolve(
      None,
      guardians_talk,
      _itinerary_stop( item_key=NOT_ON_MASTER_ROUTE ) )

   assert result is None


def Test_Resolve_TestAfricanLionTalk_ExpectSavannaLoopPin(
      stub_guardians_talk_loop_schedule_pin_resolver: None ) -> None:
   guardians_talk = GuardiansTalk(
      name=AFRICAN_LION,
      location=AFRICA_SAVANNA,
      x_coord=51.138,
      y_coord=41.279,
      start_time=TIME_10_00_AM,
      end_time=TIME_10_30_AM )

   loop_pin = GuardiansTalkLoopSchedulePinResolver.resolve(
      None,
      guardians_talk,
      _itinerary_stop( item_key=AFRICAN_LION ) )

   assert loop_pin is not None
   assert loop_pin.loop_id == 'africa_savanna_canadian_domain'
   assert loop_pin.viewing_spot_index == 0


def Test_Resolve_TestPenguinTalk_ExpectOutdoorEnclosurePin(
      stub_guardians_talk_loop_schedule_pin_resolver: None ) -> None:
   loop_pin = GuardiansTalkLoopSchedulePinResolver.resolve(
      None,
      GuardiansTalk(
         name=AFRICAN_PENGUIN,
         location=AFRICA_SAVANNA,
         x_coord=0.0,
         y_coord=0.0,
         start_time=TIME_11_00_AM,
         end_time=TIME_11_30_AM,
      ),
      _itinerary_stop( item_key=AFRICAN_PENGUIN ) )

   assert loop_pin is not None
   assert loop_pin.loop_id == 'africa_savanna_canadian_domain'
   assert loop_pin.viewing_spot_index == 1


def Test_Resolve_TestGorillaTalk_ExpectIndoorEnclosurePin(
      stub_guardians_talk_loop_schedule_pin_resolver: None ) -> None:
   loop_pin = GuardiansTalkLoopSchedulePinResolver.resolve(
      None,
      GuardiansTalk(
         name=WESTERN_LOWLAND_GORILLA,
         location=AFRICAN_RAINFOREST_PAVILION,
         x_coord=0.0,
         y_coord=0.0,
         start_time=TIME_11_00_AM,
         end_time=TIME_11_30_AM,
      ),
      _itinerary_stop( item_key=WESTERN_LOWLAND_GORILLA ) )

   assert loop_pin is not None
   assert loop_pin.loop_id == 'african_rainforest_giraffe'
   assert loop_pin.viewing_spot_index == 0


def Test_Resolve_TestLionTalk_ExpectNullEnclosurePin(
      stub_guardians_talk_loop_schedule_pin_resolver: None ) -> None:
   loop_pin = GuardiansTalkLoopSchedulePinResolver.resolve(
      None,
      GuardiansTalk(
         name=AFRICAN_LION,
         location=AFRICA_SAVANNA,
         x_coord=0.0,
         y_coord=0.0,
         start_time=TIME_11_00_AM,
         end_time=TIME_11_30_AM,
      ),
      _itinerary_stop( item_key=AFRICAN_LION ) )

   assert loop_pin is not None
   assert loop_pin.viewing_spot_index == 0


def Test_Resolve_TestRiverOtterTalk_ExpectAmericasPavilionIndoorPin(
      stub_guardians_talk_loop_schedule_pin_resolver: None ) -> None:
   loop_pin = GuardiansTalkLoopSchedulePinResolver.resolve(
      None,
      GuardiansTalk(
         name=NORTH_AMERICAN_RIVER_OTTER,
         location=AMERICAS_PAVILION,
         x_coord=0.0,
         y_coord=0.0,
         start_time=TIME_2_00_PM,
         end_time=TIME_2_30_PM,
      ),
      ItineraryStop(
         schedule_item_kind=ScheduleItemKind.GUARDIANS_TALK,
         item_key=NORTH_AMERICAN_RIVER_OTTER,
         walk_node_ids=( 'v-0100', ),
         is_fixed_time=True,
         start_time=TIME_2_00_PM,
         end_time=TIME_2_30_PM ) )

   assert loop_pin is not None
   assert loop_pin.loop_id == 'americas_pavilion'
   assert loop_pin.viewing_spot_index == 11


def Test_Resolve_TestInvalidStopTimes_ExpectNone() -> None:
   guardians_talk = GuardiansTalk(
      name=AFRICAN_LION,
      location=AFRICA_SAVANNA,
      x_coord=0.0,
      y_coord=0.0,
      start_time=TIME_10_00_AM,
      end_time=TIME_10_30_AM )

   result = GuardiansTalkLoopSchedulePinResolver.resolve(
      None,
      guardians_talk,
      ItineraryStop(
         schedule_item_kind=ScheduleItemKind.GUARDIANS_TALK,
         item_key=AFRICAN_LION,
         walk_node_ids=( 'v-0000', ),
         is_fixed_time=True,
         start_time=None,
         end_time=TIME_10_30_AM ) )

   assert result is None
