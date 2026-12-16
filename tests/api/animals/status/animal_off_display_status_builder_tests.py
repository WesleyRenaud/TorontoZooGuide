from __future__ import annotations

from datetime import date

from api_test_support.test_places import TestPlaces

from api.animals.domain.animal_viewing_scope import AnimalViewingScope
from api.animals.status.animal_off_display_status_builder import AnimalOffDisplayStatusBuilder
from api.app_string_provider import AppStringProvider
from api.shared.date_values import DateValues


SPECIES = TestPlaces.animals.MASAI_GIRAFFE
EXHIBIT = TestPlaces.exhibits.AFRICA_SAVANNA
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
CUSTOM_MESSAGE = 'The giraffes are off display for habitat maintenance.'
OUTDOOR_YARD = AnimalViewingScope.from_enclosure_name( 'Outdoor Yard' )


def Test_Build_TestCustomMessage_ExpectMappedStatus() -> None:
   status = AnimalOffDisplayStatusBuilder.build(
      species=SPECIES,
      exhibit=EXHIBIT,
      viewing_scopes=[ OUTDOOR_YARD ],
      start_date=START_DATE,
      end_date=END_DATE,
      message=CUSTOM_MESSAGE,
      is_off_display_for_season=False,
      closure_update_title=None,
      closure_update_start=None )

   assert status.species == SPECIES
   assert status.exhibit == EXHIBIT
   assert status.viewing_scopes == [ OUTDOOR_YARD ]
   assert status.start_date == START_DATE
   assert status.end_date == END_DATE
   assert status.message == CUSTOM_MESSAGE
   assert status.is_off_display_for_season is False


def Test_Build_TestMissingMessage_ExpectDefaultGuestMessage() -> None:
   unnamed_scope = AnimalViewingScope.from_enclosure_name( None )

   status = AnimalOffDisplayStatusBuilder.build(
      species=SPECIES,
      exhibit=EXHIBIT,
      viewing_scopes=[ unnamed_scope ],
      start_date=START_DATE,
      end_date=None,
      message='',
      is_off_display_for_season=False,
      closure_update_title=None,
      closure_update_start=None )

   assert status.end_date is None
   assert status.message == AppStringProvider.format(
      'guestStatus.animals.temporarilyOffDisplay',
      species=SPECIES )


def Test_Build_TestMissingMessageForSeason_ExpectSeasonGuestMessage() -> None:
   status = AnimalOffDisplayStatusBuilder.build(
      species=SPECIES,
      exhibit=EXHIBIT,
      viewing_scopes=[ OUTDOOR_YARD ],
      start_date=START_DATE,
      end_date=END_DATE,
      message='',
      is_off_display_for_season=True,
      closure_update_title=None,
      closure_update_start=None )

   assert status.is_off_display_for_season is True
   assert status.message == AppStringProvider.format(
      'guestStatus.animals.offDisplayForSeason',
      species=SPECIES )
