from __future__ import annotations

import base64
from datetime import date
from pathlib import Path

from api_test_support.frozen_datetime import patch_database_today
from api_test_support.seeded_database import SeededDatabase
from api_test_support.test_places import TestPlaces
import pytest

from api.events.coordinators.event_coordinator import EventCoordinator
from api.events.operations.event_image_writer import EventImageWriter
from api.shared.date_values import DateValues

ACTIVE_OPEN_ENDED_EVENT = 'Active open-ended event'
ACTIVE_RANGED_EVENT = 'Active ranged event'
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
DATE_2026_07_01 = DateValues.date_key_string( date( 2026, 7, 1 ) )
FUTURE_EVENT = 'Future event'
SECOND_DESCRIPTION = 'Second description.'

EVENT_NAME = 'Conservation Carousel Ride Night'
EVENT_LOCATION = 'Front Courtyard'
EVENT_DESCRIPTION = 'Evening carousel rides for a special cause.'
EVENT_LINK = 'https://www.torontozoo.com/events/carousel-night'
EVENT_START_DATE = DateValues.date_key_string( date( 2026, 6, 15 ) )
EVENT_END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
EVENT_IMAGE = f'data:image/png;base64,{ base64.b64encode( b"image-bytes" ).decode() }'


@pytest.fixture( autouse=True )
def event_images( tmp_path: Path, monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( EventImageWriter, 'FOLDER', tmp_path )


def Test_CreateEvent_TestValidEvent_ExpectPersistsEventFields(
      db: SeededDatabase,
      tmp_path: Path ) -> None:
   result = EventCoordinator.create_event(
      name=EVENT_NAME,
      location=EVENT_LOCATION,
      description=EVENT_DESCRIPTION,
      link=EVENT_LINK,
      start_date=EVENT_START_DATE,
      end_date=EVENT_END_DATE,
      image=EVENT_IMAGE )

   assert result is True

   assert db.conn is not None
   row = db.conn.execute(
      """   SELECT NAME, LOCATION, DESCRIPTION, LINK, START_DATE, END_DATE
            FROM ZooEvent
            WHERE NAME = ?;
      """,
      ( EVENT_NAME, ) ).fetchone()

   assert row is not None
   assert tuple( row ) == (
      EVENT_NAME,
      EVENT_LOCATION,
      EVENT_DESCRIPTION,
      EVENT_LINK,
      EVENT_START_DATE,
      EVENT_END_DATE,
   )
   assert ( tmp_path / 'conservation-carousel-ride-night.png' ).read_bytes() == b'image-bytes'


def Test_CreateEvent_TestOpenEndedEvent_ExpectPersistsNullEndDate(
      db: SeededDatabase ) -> None:
   result = EventCoordinator.create_event(
      name=EVENT_NAME,
      location=EVENT_LOCATION,
      description=EVENT_DESCRIPTION,
      link=EVENT_LINK,
      start_date=EVENT_START_DATE,
      end_date=None,
      image=EVENT_IMAGE )

   assert result is True

   assert db.conn is not None
   row = db.conn.execute(
      """   SELECT START_DATE, END_DATE
            FROM ZooEvent
            WHERE NAME = ?;
      """,
      ( EVENT_NAME, ) ).fetchone()

   assert row is not None
   assert tuple( row ) == ( EVENT_START_DATE, None )


def Test_CreateEvent_TestDuplicateNameAndStartDate_ExpectRejectsSecondInsert(
      db: SeededDatabase ) -> None:
   result = EventCoordinator.create_event(
      name=EVENT_NAME,
      location=EVENT_LOCATION,
      description='First description.',
      link='https://www.torontozoo.com/events/one',
      start_date=EVENT_START_DATE,
      end_date=None,
      image=EVENT_IMAGE )

   assert result is True

   result = EventCoordinator.create_event(
      name=EVENT_NAME,
      location=AFRICA_SAVANNA,
      description=SECOND_DESCRIPTION,
      link='https://www.torontozoo.com/events/two',
      start_date=EVENT_START_DATE,
      end_date=None,
      image=EVENT_IMAGE )

   assert result is False

   result = EventCoordinator.create_event(
      name=EVENT_NAME,
      location=AFRICA_SAVANNA,
      description=SECOND_DESCRIPTION,
      link='https://www.torontozoo.com/events/two',
      start_date=DATE_2026_07_01,
      end_date=None,
      image=EVENT_IMAGE )

   assert result is True


def Test_GetEventsForVisitDate_TestMixedEventDates_ExpectUpcomingAndExcludesExpired(
      db: SeededDatabase,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   patch_database_today( monkeypatch, date( 2026, 6, 15 ) )

   result = EventCoordinator.create_event(
      name=ACTIVE_OPEN_ENDED_EVENT,
      location=EVENT_LOCATION,
      description='Still happening.',
      link='https://www.torontozoo.com/events/active',
      start_date=DateValues.date_key_string( date( 2026, 6, 1 ) ),
      end_date=None,
      image=EVENT_IMAGE )

   assert result is True

   result = EventCoordinator.create_event(
      name=ACTIVE_RANGED_EVENT,
      location=AFRICA_SAVANNA,
      description='Ends later.',
      link='https://www.torontozoo.com/events/ranged',
      start_date=DateValues.date_key_string( date( 2026, 6, 10 ) ),
      end_date=EVENT_END_DATE,
      image=EVENT_IMAGE )

   assert result is True

   result = EventCoordinator.create_event(
      name=FUTURE_EVENT,
      location='Indo-Malaya',
      description='Starts later.',
      link='https://www.torontozoo.com/events/future',
      start_date=DATE_2026_07_01,
      end_date=DateValues.date_key_string( date( 2026, 7, 15 ) ),
      image=EVENT_IMAGE )

   assert result is True

   result = EventCoordinator.create_event(
      name='Expired event',
      location=TestPlaces.exhibits.CANADIAN_DOMAIN,
      description='Already ended.',
      link='https://www.torontozoo.com/events/expired',
      start_date=DateValues.date_key_string( date( 2026, 5, 1 ) ),
      end_date=DateValues.date_key_string( date( 2026, 5, 31 ) ),
      image=EVENT_IMAGE )

   assert result is True

   events = EventCoordinator.get_events_for_visit_date(
      month='June',
      day=15,
      year=2026 )

   assert [ event.name for event in events ] == [
      ACTIVE_OPEN_ENDED_EVENT,
      ACTIVE_RANGED_EVENT,
      FUTURE_EVENT,
   ]
