from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.scheduling.core.guest_item_schedule_status_checker import GuestItemScheduleStatusChecker
from api.models import Animal
from api.models import Attraction
from api.models import Itinerary
from api.models import ItineraryTransportation
from api.shared.date_values import DateValues

AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
CONSERVATION_CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL
TIME_10_30_AM = DateValues.display_time_string( time( 10, 30 ) )

VISIT_DATE = DateValues.date_key_string( date( 2026, 6, 20 ) )
ARRIVAL_TIME = DateValues.display_time_string( time( 9, 30 ) )
DEPARTURE_TIME = DateValues.display_time_string( time( 17, 0 ) )

SCHEDULED_LION = Animal(
   species=TestPlaces.animals.AFRICAN_LION,
   exhibit=AFRICA_SAVANNA,
   start_time=DateValues.display_time_string( time( 10, 0 ) ),
   end_time=TIME_10_30_AM,
)

UNSCHEDULED_CHEETAH = Animal(
   species=TestPlaces.animals.CHEETAH,
   exhibit=TestPlaces.exhibits.INDO_MALAYA_OUTDOOR,
)

UNSCHEDULED_CAROUSEL = Attraction(
   name=CONSERVATION_CAROUSEL,
   free_with_admission=True,
)

SCHEDULED_CAROUSEL = Attraction(
   name=CONSERVATION_CAROUSEL,
   free_with_admission=True,
   start_time=DateValues.display_time_string( time( 11, 0 ) ),
   end_time=DateValues.display_time_string( time( 11, 20 ) ),
)

UNSCHEDULED_ZOOMOBILE = ItineraryTransportation(
   name=TestPlaces.transportation.ZOOMMOBILE,
   added_as_attraction=True,
)

BULK_EVALUATED_ZOOMOBILE = ItineraryTransportation(
   name=TestPlaces.transportation.ZOOMMOBILE,
   added_as_attraction=False,
   bulk_transit_evaluated=True,
)

SCHEDULED_ZOOMOBILE = ItineraryTransportation(
   name=TestPlaces.transportation.ZOOMMOBILE,
   added_as_attraction=True,
   start_time=DateValues.display_time_string( time( 11, 30 ) ),
   end_time=DateValues.display_time_string( time( 12, 45 ) ),
)

SCHEDULED_PENGUIN = Animal(
   species=TestPlaces.animals.AFRICAN_PENGUIN,
   exhibit=AFRICA_SAVANNA,
   enclosure_name=TestPlaces.enclosures.OUTDOOR,
   start_time=TIME_10_30_AM,
   end_time=DateValues.display_time_string( time( 10, 35 ) ),
)


def _itinerary(
      *,
      animals: list[ Animal ],
      attractions: list[ Attraction ] | None = None,
      transportations: list[ ItineraryTransportation ] | None = None ) -> Itinerary:
   return ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=animals,
      attractions=attractions or [],
      transportations=transportations or [],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME )


def Test_HasUnscheduledGuestItems_TestUnscheduledAnimalsAndAttractions_ExpectTrue() -> None:
   itinerary = _itinerary(
      animals=[ SCHEDULED_LION, UNSCHEDULED_CHEETAH ],
      attractions=[ UNSCHEDULED_CAROUSEL ] )

   has_unscheduled = GuestItemScheduleStatusChecker.has_unscheduled_guest_items(
      itinerary )

   assert has_unscheduled


def Test_HasUnscheduledGuestItems_TestUnscheduledTransportation_ExpectTrue() -> None:
   itinerary = _itinerary(
      animals=[ SCHEDULED_LION ],
      transportations=[ UNSCHEDULED_ZOOMOBILE ] )

   has_unscheduled = GuestItemScheduleStatusChecker.has_unscheduled_guest_items(
      itinerary )

   assert has_unscheduled


def Test_HasUnscheduledGuestItems_TestBulkEvaluatedTransit_ExpectFalse() -> None:
   itinerary = _itinerary(
      animals=[ SCHEDULED_LION ],
      transportations=[ BULK_EVALUATED_ZOOMOBILE ] )

   has_unscheduled = GuestItemScheduleStatusChecker.has_unscheduled_guest_items(
      itinerary )

   assert not has_unscheduled


def Test_HasUnscheduledGuestItems_TestFullyScheduledGuestItems_ExpectFalse() -> None:
   itinerary = _itinerary(
      animals=[ SCHEDULED_LION ],
      attractions=[ SCHEDULED_CAROUSEL ],
      transportations=[ SCHEDULED_ZOOMOBILE ] )

   has_unscheduled = GuestItemScheduleStatusChecker.has_unscheduled_guest_items(
      itinerary )

   assert not has_unscheduled


def Test_HasUnscheduledGuestItems_TestTransportationOnlyAnimal_ExpectFalse() -> None:
   giraffe = Animal(
      species=TestPlaces.animals.MASAI_GIRAFFE,
      exhibit=AFRICA_SAVANNA,
      enclosure_name=TestPlaces.enclosures.OUTDOOR,
      added_by_transportation=True )
   itinerary = _itinerary(
      animals=[
         SCHEDULED_LION,
         giraffe,
      ] )

   has_unscheduled = GuestItemScheduleStatusChecker.has_unscheduled_guest_items(
      itinerary )

   assert not has_unscheduled


def Test_HasUnscheduledGuestItems_TestLionAndPenguinFullyScheduled_ExpectFalse() -> None:
   itinerary = _itinerary(
      animals=[
         SCHEDULED_LION,
         SCHEDULED_PENGUIN,
      ] )

   has_unscheduled = GuestItemScheduleStatusChecker.has_unscheduled_guest_items(
      itinerary )
   scheduled_species = {
      animal.species
      for animal in itinerary.animals
      if GuestItemScheduleStatusChecker.has_schedule_times(
         animal.start_time,
         animal.end_time )
   }

   assert not has_unscheduled
   assert scheduled_species == {
      SCHEDULED_LION.species,
      SCHEDULED_PENGUIN.species,
   }
