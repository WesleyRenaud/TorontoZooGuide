from __future__ import annotations

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.scheduling.bulk.master_route_loop_animal_grouper import MasterRouteLoopAnimalGrouper
from api.itinerary.scheduling.bulk.master_route_loop_stop_grouper import MasterRouteLoopStopGrouper
from api.shared.enums.position import Position
from api.walk_graph.master_route_provider import MasterRouteProvider

AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA

def _animal_record(
      *,
      species: str,
      exhibit: str,
      enclosure_name: str | None = None ) -> ItineraryAnimalRecord:
   return ItineraryAnimalRecord(
      species=species,
      exhibit=exhibit,
      enclosure_name=enclosure_name,
      old_likelihood=None,
      new_likelihood=100,
   )


AFRICAN_LION = _animal_record(
   species=TestPlaces.animals.AFRICAN_LION,
   exhibit=AFRICA_SAVANNA,
)
INDO_CHEETAH = _animal_record(
   species=TestPlaces.animals.CHEETAH,
   exhibit=TestPlaces.exhibits.INDO_MALAYA_OUTDOOR,
)
AFRICAN_PENGUIN = _animal_record(
   species=TestPlaces.animals.AFRICAN_PENGUIN,
   exhibit=AFRICA_SAVANNA,
   enclosure_name=TestPlaces.enclosures.OUTDOOR,
)
AFRICA_SAVANNA_CHEETAH = _animal_record(
   species=TestPlaces.animals.CHEETAH,
   exhibit=AFRICA_SAVANNA,
)
WARTHOG = _animal_record(
   species='Warthog',
   exhibit=AFRICA_SAVANNA,
)
MASAI_GIRAFFE = _animal_record(
   species=TestPlaces.animals.MASAI_GIRAFFE,
   exhibit=AFRICA_SAVANNA,
   enclosure_name=TestPlaces.enclosures.OUTDOOR,
)
UNKNOWN_ANIMAL = _animal_record(
   species='Unknown Animal',
   exhibit='Nowhere',
)

ROUTE_INDEX_BY_STOP_KEY = {
   AFRICAN_PENGUIN.master_route_stop_key(): 0,
   AFRICAN_LION.master_route_stop_key(): 1,
   AFRICA_SAVANNA_CHEETAH.master_route_stop_key(): 2,
   WARTHOG.master_route_stop_key(): 3,
   MASAI_GIRAFFE.master_route_stop_key(): 4,
   INDO_CHEETAH.master_route_stop_key(): 5,
   UNKNOWN_ANIMAL.master_route_stop_key(): 6,
}

LOOP_INDEX_BY_STOP_KEY = {
   AFRICAN_PENGUIN.master_route_stop_key(): 0,
   AFRICAN_LION.master_route_stop_key(): 0,
   AFRICA_SAVANNA_CHEETAH.master_route_stop_key(): 0,
   WARTHOG.master_route_stop_key(): 0,
   MASAI_GIRAFFE.master_route_stop_key(): 1,
   INDO_CHEETAH.master_route_stop_key(): 2,
}


@pytest.fixture
def stub_master_route_loop_stop_grouper( monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      MasterRouteProvider,
      'route_index_by_stop_key',
      lambda: ROUTE_INDEX_BY_STOP_KEY )
   monkeypatch.setattr(
      MasterRouteProvider,
      'loop_index_by_stop_key',
      lambda: LOOP_INDEX_BY_STOP_KEY )


def Test_Group_TestMixedLoopAndUnmappedAnimals_ExpectSortedLoopGroups(
      stub_master_route_loop_stop_grouper: None ) -> None:
   animals = [
      AFRICAN_LION,
      INDO_CHEETAH,
      AFRICAN_PENGUIN,
      UNKNOWN_ANIMAL,
   ]

   groups = MasterRouteLoopStopGrouper.group( animals )

   assert [ animal.species for animal in groups[ Position.FIRST ] ] == [
      AFRICAN_PENGUIN.species,
      AFRICAN_LION.species,
   ]
   assert [ animal.species for animal in groups[ Position.SECOND ] ] == [
      INDO_CHEETAH.species,
   ]
   assert [ animal.species for animal in groups[ Position.THIRD ] ] == [
      UNKNOWN_ANIMAL.species,
   ]


def Test_Group_TestWarthogBeforeGiraffe_ExpectSeparateLoopGroupsInRouteOrder(
      stub_master_route_loop_stop_grouper: None ) -> None:
   animals = [
      MASAI_GIRAFFE,
      WARTHOG,
   ]

   groups = MasterRouteLoopStopGrouper.group( animals )

   assert [ animal.species for animal in groups[ Position.FIRST ] ] == [ WARTHOG.species ]
   assert [ animal.species for animal in groups[ Position.SECOND ] ] == [
      MASAI_GIRAFFE.species,
   ]


def Test_Group_TestSavannaLoopAnimals_ExpectSingleLoopGroup(
      stub_master_route_loop_stop_grouper: None ) -> None:
   animals = [
      AFRICAN_LION,
      AFRICA_SAVANNA_CHEETAH,
      AFRICAN_PENGUIN,
   ]

   groups = MasterRouteLoopStopGrouper.group( animals )

   assert [ animal.species for animal in groups[ Position.FIRST ] ] == [
      AFRICAN_PENGUIN.species,
      AFRICAN_LION.species,
      AFRICA_SAVANNA_CHEETAH.species,
   ]


def Test_Group_TestAnimalGrouperDelegate_ExpectSameGroups(
      stub_master_route_loop_stop_grouper: None ) -> None:
   animals = [
      AFRICAN_LION,
      INDO_CHEETAH,
      AFRICAN_PENGUIN,
      UNKNOWN_ANIMAL,
   ]

   groups = MasterRouteLoopAnimalGrouper.group( animals )

   assert groups == MasterRouteLoopStopGrouper.group( animals )


def Test_Group_TestEmptyStops_ExpectEmpty() -> None:
   stops: list[ ItineraryAnimalRecord ] = []

   groups = MasterRouteLoopStopGrouper.group( stops )

   assert groups == []
