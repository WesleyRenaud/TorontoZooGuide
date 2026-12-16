from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.request_connection_test_support import STUB_REQUEST_CONNECTION
from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.attraction_schedule_item_key import AttractionScheduleItemKey
from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_attraction_record import ItineraryAttractionRecord
from api.itinerary.data_access.itinerary_status_provider import ItineraryStatusProvider
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.warnings.schedule_item_not_on_itinerary_warning_builder import ScheduleItemNotOnItineraryWarningBuilder
from api.shared.date_values import DateValues
from api.shared.enums import Position
from api.walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey

AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
INDO_MALAYA_OUTDOOR = TestPlaces.exhibits.INDO_MALAYA_OUTDOOR

SAVED = SavedItinerary(
   date_value=DateValues.date_key_string( date( 2026, 6, 15 ) ),
   arrival_time=DateValues.display_time_string( time( 9, 30 ) ),
   departure_time=DateValues.display_time_string( time( 17, 0 ) ),
   animal_rows=[
      ItineraryAnimalRecord(
         species=TestPlaces.animals.AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         old_likelihood=None,
         new_likelihood=100 ),
      ItineraryAnimalRecord(
         species=TestPlaces.animals.AFRICAN_PENGUIN,
         exhibit=AFRICA_SAVANNA,
         enclosure_name=TestPlaces.enclosures.OUTDOOR,
         old_likelihood=None,
         new_likelihood=100 ),
   ],
   attraction_rows=[
      ItineraryAttractionRecord(
         attraction=TestPlaces.attractions.CONSERVATION_CAROUSEL,
         old_likelihood=None,
         new_likelihood=100 ),
   ],
)


@pytest.fixture
def stub_no_suppressed_status( monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      ItineraryStatusProvider,
      'is_itinerary_error_suppressed',
      lambda _conn, _error_type: False )


def Test_SavedItineraryHasScheduleItem_TestAnimalWithoutEnclosure_ExpectTrue() -> None:
   lion = SAVED.animal_rows[ Position.FIRST ]
   key = ViewingSpotNameKey( species=lion.species, exhibit=lion.exhibit )

   found = ScheduleItemNotOnItineraryWarningBuilder.saved_itinerary_has_schedule_item(
      SAVED,
      key )

   assert found is True


def Test_SavedItineraryHasScheduleItem_TestAnimalWithEnclosure_ExpectTrue() -> None:
   penguin = SAVED.animal_rows[ Position.SECOND ]
   key = ViewingSpotNameKey(
      species=penguin.species,
      exhibit=penguin.exhibit,
      enclosure_name=penguin.enclosure_name )

   found = ScheduleItemNotOnItineraryWarningBuilder.saved_itinerary_has_schedule_item(
      SAVED,
      key )

   assert found is True


def Test_SavedItineraryHasScheduleItem_TestMissingAnimal_ExpectFalse() -> None:
   key = ViewingSpotNameKey( species=TestPlaces.animals.CHEETAH, exhibit=INDO_MALAYA_OUTDOOR )

   found = ScheduleItemNotOnItineraryWarningBuilder.saved_itinerary_has_schedule_item(
      SAVED,
      key )

   assert found is False


def Test_SavedItineraryHasScheduleItem_TestAttraction_ExpectTrue() -> None:
   attraction = SAVED.attraction_rows[ Position.FIRST ]
   key = AttractionScheduleItemKey( name=attraction.attraction )

   found = ScheduleItemNotOnItineraryWarningBuilder.saved_itinerary_has_schedule_item(
      SAVED,
      key )

   assert found is True


def Test_IsRequired_TestConfirming_ExpectFalse(
      stub_no_suppressed_status: None ) -> None:
   key = ViewingSpotNameKey( species=TestPlaces.animals.CHEETAH, exhibit=INDO_MALAYA_OUTDOOR )
   confirming_schedule_item_not_on_itinerary = True

   required = ScheduleItemNotOnItineraryWarningBuilder.is_required(
      STUB_REQUEST_CONNECTION,
      SAVED,
      key,
      confirming_schedule_item_not_on_itinerary=confirming_schedule_item_not_on_itinerary )

   assert required is False


def Test_IsRequired_TestMissingItem_ExpectTrue(
      stub_no_suppressed_status: None ) -> None:
   key = ViewingSpotNameKey( species=TestPlaces.animals.CHEETAH, exhibit=INDO_MALAYA_OUTDOOR )
   confirming_schedule_item_not_on_itinerary = False

   required = ScheduleItemNotOnItineraryWarningBuilder.is_required(
      STUB_REQUEST_CONNECTION,
      SAVED,
      key,
      confirming_schedule_item_not_on_itinerary=confirming_schedule_item_not_on_itinerary )

   assert required is True
