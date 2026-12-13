from __future__ import annotations

from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.scheduling.core.guest_item_schedule_status_checker import GuestItemScheduleStatusChecker
from api.models import Animal
from api.models import Attraction
from api.models import Itinerary
from api.models import ItineraryTransportation

AFRICA_SAVANNA = 'Africa Savanna'
CONSERVATION_CAROUSEL = 'Conservation Carousel'
TIME_10_30_AM = '10:30 AM'

VISIT_DATE = '2026-06-20'
ARRIVAL_TIME = '9:30 AM'
DEPARTURE_TIME = '5:00 PM'

SCHEDULED_LION = Animal(
   species='African Lion',
   exhibit=AFRICA_SAVANNA,
   start_time='10:00 AM',
   end_time=TIME_10_30_AM,
)

UNSCHEDULED_CHEETAH = Animal(
   species='Cheetah',
   exhibit='Indo-Malaya Outdoor',
)

UNSCHEDULED_CAROUSEL = Attraction(
   name=CONSERVATION_CAROUSEL,
   free_with_admission=True,
)

SCHEDULED_CAROUSEL = Attraction(
   name=CONSERVATION_CAROUSEL,
   free_with_admission=True,
   start_time='11:00 AM',
   end_time='11:20 AM',
)

UNSCHEDULED_ZOOMOBILE = ItineraryTransportation(
   name='Zoomobile',
   added_as_attraction=True,
)

BULK_EVALUATED_ZOOMOBILE = ItineraryTransportation(
   name='Zoomobile',
   added_as_attraction=False,
   bulk_transit_evaluated=True,
)

SCHEDULED_ZOOMOBILE = ItineraryTransportation(
   name='Zoomobile',
   added_as_attraction=True,
   start_time='11:30 AM',
   end_time='12:45 PM',
)

SCHEDULED_PENGUIN = Animal(
   species='African Penguin',
   exhibit=AFRICA_SAVANNA,
   enclosure_name='Outdoor',
   start_time=TIME_10_30_AM,
   end_time='10:35 AM',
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
      species='Masai Giraffe',
      exhibit=AFRICA_SAVANNA,
      enclosure_name='Outdoor',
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
