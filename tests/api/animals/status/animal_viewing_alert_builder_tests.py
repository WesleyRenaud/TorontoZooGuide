from __future__ import annotations

from datetime import date

from api_test_support.test_places import TestPlaces

from api.animals.status.animal_viewing_alert_builder import AnimalViewingAlertBuilder
from api.app_string_provider import AppStringProvider
from api.shared.date_values import DateValues


SPECIES = TestPlaces.animals.AFRICAN_LION
EXHIBIT = TestPlaces.exhibits.AFRICA_SAVANNA
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 15 ) )
CUSTOM_MESSAGE = 'Viewing may be limited during feeding time.'


def Test_Build_TestCustomMessage_ExpectMappedAlert() -> None:
   alert = AnimalViewingAlertBuilder.build(
      species=SPECIES,
      exhibit=EXHIBIT,
      alert_start_date=START_DATE,
      alert_end_date=END_DATE,
      message=CUSTOM_MESSAGE )

   assert alert.species == SPECIES
   assert alert.exhibit == EXHIBIT
   assert alert.start_date == START_DATE
   assert alert.end_date == END_DATE
   assert alert.message == CUSTOM_MESSAGE


def Test_Build_TestMissingMessage_ExpectDefaultGuestMessage() -> None:
   alert = AnimalViewingAlertBuilder.build(
      species=SPECIES,
      exhibit=EXHIBIT,
      alert_start_date=START_DATE,
      alert_end_date=None,
      message='' )

   assert alert.end_date is None
   assert alert.message == AppStringProvider.format(
      'guestStatus.animals.viewingAlert',
      species=SPECIES )
