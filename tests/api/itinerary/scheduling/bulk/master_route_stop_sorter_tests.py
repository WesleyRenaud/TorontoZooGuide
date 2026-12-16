from __future__ import annotations

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_attraction_record import ItineraryAttractionRecord
from api.itinerary.scheduling.bulk.master_route_stop_sorter import MasterRouteStopSorter
from api.shared.enums.position import Position
from api.walk_graph.master_route_provider import MasterRouteProvider

AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA

LION = ItineraryAnimalRecord(
   species=TestPlaces.animals.AFRICAN_LION,
   exhibit=AFRICA_SAVANNA,
   old_likelihood=None,
   new_likelihood=100,
)

ROUTE_INDEX_BY_STOP_KEY = {
   LION.master_route_stop_key(): 0,
}


@pytest.fixture
def stub_master_route_indexes( monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      MasterRouteProvider,
      'route_index_by_stop_key',
      lambda: ROUTE_INDEX_BY_STOP_KEY )


def Test_Sort_TestUnmappedAttractions_ExpectMappedFirstThenNameOrder(
      stub_master_route_indexes: None ) -> None:
   unmapped_b = ItineraryAttractionRecord(
      attraction='ZZZ Unmapped Attraction B',
      old_likelihood=None,
      new_likelihood=100 )
   unmapped_a = ItineraryAttractionRecord(
      attraction='AAA Unmapped Attraction A',
      old_likelihood=None,
      new_likelihood=100 )

   ordered = MasterRouteStopSorter.sort( [ unmapped_b, LION, unmapped_a ] )

   assert ordered[ Position.FIRST ].species == LION.species
   assert [
      stop.attraction
      for stop in ordered[ Position.SECOND: ]
   ] == [
      unmapped_a.attraction,
      unmapped_b.attraction,
   ]


def Test_Sort_TestEmptyStops_ExpectEmpty(
      stub_master_route_indexes: None ) -> None:
   stops: list[ ItineraryAnimalRecord ] = []

   ordered = MasterRouteStopSorter.sort( stops )

   assert ordered == []


def Test_Sort_TestUnmappedAnimal_ExpectExhibitNameOrder(
      stub_master_route_indexes: None ) -> None:
   zebra = ItineraryAnimalRecord(
      species=TestPlaces.animals.GREVYS_ZEBRA,
      exhibit=AFRICA_SAVANNA,
      old_likelihood=None,
      new_likelihood=100 )

   ordered = MasterRouteStopSorter.sort( [ zebra ] )

   assert ordered == [ zebra ]
