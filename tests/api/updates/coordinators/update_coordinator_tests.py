from __future__ import annotations

from datetime import date

from api_test_support.frozen_datetime import patch_database_today
from api_test_support.seeded_database import SeededDatabase
import pytest

from api.shared.date_values import DateValues
from api.shared.enums.position import Position
from api.updates.coordinators.update_coordinator import UpdateCoordinator

DATE_2026_06_01 = DateValues.date_key_string( date( 2026, 6, 1 ) )
DATE_2026_06_30 = DateValues.date_key_string( date( 2026, 6, 30 ) )
DATE_2026_07_15 = DateValues.date_key_string( date( 2026, 7, 15 ) )
UPDATED_CALF_DETAILS = 'Updated calf details.'

UPDATE_TITLE = 'New baby giraffe'
UPDATE_DESCRIPTION = 'Come meet the new calf.'
UPDATE_TYPE = 'animal_arrival'
UPDATE_START_DATE = DateValues.date_key_string( date( 2026, 6, 15 ) )
VISIT_MONTH = 'June'
VISIT_DAY = 15
VISIT_YEAR = 2026


def Test_CreateUpdate_TestBlankStartDate_ExpectUsesToday(
      db: SeededDatabase,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   patch_database_today( monkeypatch, date( 2026, 6, 15 ) )

   result = UpdateCoordinator.create_update(
      title='Zoomobile update',
      description='Route change today.',
      update_type='Closure',
      start_date='',
      end_date=None )

   assert result

   updates = UpdateCoordinator.get_updates_for_visit_date(
      month=VISIT_MONTH,
      day=VISIT_DAY,
      year=VISIT_YEAR )

   assert len( updates ) == 1
   assert updates[ Position.FIRST ].start_date == UPDATE_START_DATE


def Test_CreateEndAndEditUpdate_TestLifecycle_ExpectActiveUpdateResultsChange(
      db: SeededDatabase,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   patch_database_today( monkeypatch, date( 2026, 6, 15 ) )

   created = UpdateCoordinator.create_update(
      title=UPDATE_TITLE,
      description=UPDATE_DESCRIPTION,
      update_type=UPDATE_TYPE,
      start_date=UPDATE_START_DATE,
      end_date=None )

   assert created is True

   updates = UpdateCoordinator.get_updates_for_visit_date(
      month=VISIT_MONTH,
      day=VISIT_DAY,
      year=VISIT_YEAR )

   assert len( updates ) == 1
   result = updates[ Position.FIRST ].to_dict()

   assert result == {
      'title': UPDATE_TITLE,
      'description': UPDATE_DESCRIPTION,
      'type': 'Animal Arrival',
      'start_date': UPDATE_START_DATE,
      'end_date': None,
      'has_image': False,
   }

   result = UpdateCoordinator.edit_update(
      title=UPDATE_TITLE,
      start_date=UPDATE_START_DATE,
      description=UPDATED_CALF_DETAILS,
      update_type='Closure',
      end_date=DATE_2026_07_15 )

   assert result is True

   updates = UpdateCoordinator.get_updates_for_visit_date( month='July', day=1, year=2026 )

   assert len( updates ) == 1
   result = updates[ Position.FIRST ].to_dict()

   assert result == {
      'title': UPDATE_TITLE,
      'description': UPDATED_CALF_DETAILS,
      'type': 'Closure',
      'start_date': UPDATE_START_DATE,
      'end_date': DATE_2026_07_15,
      'has_image': False,
   }

   result = UpdateCoordinator.edit_update(
      title=UPDATE_TITLE,
      start_date=UPDATE_START_DATE,
      description=UPDATED_CALF_DETAILS,
      update_type='Closure',
      end_date=None )

   assert result is True

   updates = UpdateCoordinator.get_updates_for_visit_date( month='August', day=1, year=2026 )

   assert updates[ Position.FIRST ].end_date is None

   result = UpdateCoordinator.end_update( UPDATE_TITLE, UPDATE_START_DATE, DateValues.date_key_string( date( 2026, 6, 14 ) ) )

   assert result is True
   updates_for_visit_date = UpdateCoordinator.get_updates_for_visit_date(
      month=VISIT_MONTH,
      day=VISIT_DAY,
      year=VISIT_YEAR )

   assert updates_for_visit_date == []


def Test_EndUpdate_TestEndsOnVisitDate_ExpectShownOnThatDate(
      db: SeededDatabase,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   patch_database_today( monkeypatch, date( 2026, 6, 15 ) )

   result = UpdateCoordinator.create_update(
      title=UPDATE_TITLE,
      description=UPDATE_DESCRIPTION,
      update_type=UPDATE_TYPE,
      start_date=UPDATE_START_DATE,
      end_date=None )

   assert result

   result = UpdateCoordinator.end_update(
      UPDATE_TITLE,
      UPDATE_START_DATE,
      UPDATE_START_DATE )

   assert result is True
   updates_for_visit_date = UpdateCoordinator.get_updates_for_visit_date(
      month=VISIT_MONTH,
      day=VISIT_DAY,
      year=VISIT_YEAR )

   assert [ update.title for update in updates_for_visit_date ] == [ UPDATE_TITLE ]


def Test_GetUnexpiredUpdates_TestFutureAndExpiredUpdates_ExpectFutureOnly(
      db: SeededDatabase,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   patch_database_today( monkeypatch, date( 2026, 6, 15 ) )

   result = UpdateCoordinator.create_update(
      title='Future update',
      description='This starts later.',
      update_type='Closure',
      start_date=DateValues.date_key_string( date( 2026, 7, 1 ) ),
      end_date=DateValues.date_key_string( date( 2026, 7, 31 ) ) )

   assert result

   result = UpdateCoordinator.create_update(
      title='Expired update',
      description='This already ended.',
      update_type='Closure',
      start_date=DateValues.date_key_string( date( 2026, 5, 1 ) ),
      end_date=DateValues.date_key_string( date( 2026, 5, 31 ) ) )

   assert result

   updates_for_visit_date = UpdateCoordinator.get_updates_for_visit_date(
      month=VISIT_MONTH,
      day=VISIT_DAY,
      year=VISIT_YEAR )

   assert updates_for_visit_date == []

   update_options = UpdateCoordinator.get_unexpired_updates()

   assert [ update.title for update in update_options ] == [ 'Future update' ]


def Test_CreateUpdate_TestConsoleStatusTypes_ExpectPersistAnimalBirthAndPassing(
      db: SeededDatabase ) -> None:
   result = UpdateCoordinator.create_update(
      'Animal birth',
      'A new animal was born.',
      'animal birth',
      DATE_2026_06_01,
      DATE_2026_06_30,
   )

   assert result is True
   result = UpdateCoordinator.create_update(
      'Animal passing',
      'An animal has passed.',
      'animal_passing',
      DATE_2026_06_01,
      DATE_2026_06_30,
   )

   assert result is True
