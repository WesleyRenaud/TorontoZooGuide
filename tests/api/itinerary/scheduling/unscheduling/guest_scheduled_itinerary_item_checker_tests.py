from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_attraction_record import ItineraryAttractionRecord
from api.itinerary.data_access.itinerary_event_record import ItineraryEventRecord
from api.itinerary.data_access.itinerary_guardians_talk_record import ItineraryGuardiansTalkRecord
from api.itinerary.data_access.itinerary_transportation_record import ItineraryTransportationRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.scheduling.unscheduling.guest_scheduled_itinerary_item_checker import GuestScheduledItineraryItemChecker
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryEventType

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
TIME_11_00_AM = DateValues.display_time_string( time( 11, 0 ) )
TIME_11_20_AM = DateValues.display_time_string( time( 11, 20 ) )

VISIT_DATE = DateValues.date_key_string( date( 2026, 6, 15 ) )
ARRIVAL_TIME = DateValues.display_time_string( time( 9, 30 ) )
DEPARTURE_TIME = DateValues.display_time_string( time( 17, 0 ) )


def Test_HasItems_TestScheduledAnimal_ExpectTrue() -> None:
   saved = SavedItinerary(
      date_value=VISIT_DATE,
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME,
      animal_rows=[
         ItineraryAnimalRecord(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            old_likelihood=None,
            new_likelihood=100,
            start_time=DateValues.display_time_string( time( 10, 0 ) ),
            end_time=DateValues.display_time_string( time( 10, 8 ) ) ),
      ],
   )

   has_items = GuestScheduledItineraryItemChecker.has_items( saved )

   assert has_items


def Test_HasItems_TestEventRowsOnly_ExpectTrue() -> None:
   saved = SavedItinerary(
      date_value=VISIT_DATE,
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME,
      event_rows=[
         ItineraryEventRecord(
            event_type=ItineraryEventType.LUNCH,
            start_time=DateValues.display_time_string( time( 12, 0 ) ),
            end_time=DateValues.display_time_string( time( 12, 30 ) ) ),
      ],
   )

   has_items = GuestScheduledItineraryItemChecker.has_items( saved )

   assert has_items


def Test_HasItems_TestUnscheduledOnly_ExpectFalse() -> None:
   saved = SavedItinerary(
      date_value=VISIT_DATE,
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME,
      animal_rows=[
         ItineraryAnimalRecord(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            old_likelihood=None,
            new_likelihood=100 ),
      ],
   )

   has_items = GuestScheduledItineraryItemChecker.has_items( saved )

   assert not has_items


def Test_HasItems_TestScheduledAttraction_ExpectTrue() -> None:
   saved = SavedItinerary(
      date_value=VISIT_DATE,
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME,
      attraction_rows=[
         ItineraryAttractionRecord(
            attraction=TestPlaces.attractions.CONSERVATION_CAROUSEL,
            old_likelihood=None,
            new_likelihood=100,
            start_time=TIME_11_00_AM,
            end_time=TIME_11_20_AM ),
      ],
   )

   has_items = GuestScheduledItineraryItemChecker.has_items( saved )

   assert has_items


def Test_HasItems_TestScheduledTransportation_ExpectTrue() -> None:
   saved = SavedItinerary(
      date_value=VISIT_DATE,
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME,
      transportation_rows=[
         ItineraryTransportationRecord(
            transportation=TestPlaces.transportation.ZOOMMOBILE,
            old_likelihood=None,
            new_likelihood=100,
            added_as_attraction=True,
            start_time=TIME_11_00_AM,
            end_time=TIME_11_20_AM ),
      ],
   )

   has_items = GuestScheduledItineraryItemChecker.has_items( saved )

   assert has_items


def Test_HasItems_TestGuardiansTalkOnly_ExpectFalse() -> None:
   saved = SavedItinerary(
      date_value=VISIT_DATE,
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME,
      guardians_talk_rows=[
         ItineraryGuardiansTalkRecord(
            talk_name=AFRICAN_LION,
            start_time=DateValues.display_time_string( time( 14, 0 ) ),
            end_time=DateValues.display_time_string( time( 14, 30 ) ),
            is_deleted=False ),
      ],
   )

   has_items = GuestScheduledItineraryItemChecker.has_items( saved )

   assert not has_items
