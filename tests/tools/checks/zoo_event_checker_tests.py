from __future__ import annotations

from datetime import date
from io import BytesIO
from pathlib import Path
import sqlite3
from typing import NamedTuple

from PIL import Image
import pytest

from api.events.operations.event_image_writer import EventImageWriter
from api.models import Event
from api.shared.date_span import DateSpan
from api.shared.date_values import DateValues
from tools.checks.check_report import CheckReport
from tools.checks.website_page import WebsitePage
from tools.checks.website_zoo_event import WebsiteZooEvent
from tools.checks.zoo_event_checker import ZooEventChecker

DATE_2026_08_02 = DateValues.date_key_string( date( 2026, 8, 2 ) )
DATE_2026_08_31 = DateValues.date_key_string( date( 2026, 8, 31 ) )
DATE_2026_09_02 = DateValues.date_key_string( date( 2026, 9, 2 ) )
DATE_2027_01_03 = DateValues.date_key_string( date( 2027, 1, 3 ) )
GET_20_OFF_ALL_NOVEMBER_LONG = 'Get 20% Off All November Long!'
GLOW_IN_THE_WILD = 'Glow In The Wild'
JOURNEY_THROUGH_AN_ILLUMINATED_ANIMAL_LANTERN_EXPE = 'Journey Through an Illuminated Animal Lantern Experience!'
MEMBER_MONDAYS = 'Member Mondays'
STORED_DESCRIPTION = 'Stored description'
VETERANS_MILITARY_APPRECIATION_WEEK = 'Veterans & Military Appreciation Week'

class ZooEventRow( NamedTuple ):
   name: str
   start_date: str
   end_date: str


TODAY = date( 2026, 11, 13 )


def thumbnail() -> bytes:
   source = BytesIO()
   Image.new( 'RGB', ( 2, 2 ), ( 12, 34, 56 ) ).save( source, format='JPEG' )
   return source.getvalue()


def card(
      name: str,
      href: str,
      card_date: str,
      description: str,
      image: str = '' ) -> str:
   thumbnail = '' if image == '' else f'<img src="{ image }">'
   return (
      '<article class="card-slider-item">'
      f'<a href="{ href }">'
      f'{ thumbnail }'
      f'<h2>{ name }</h2>'
      f'<p class="card-date">{ card_date }</p>'
      f'<p>{ description }</p>'
      '</a></article>'
   )


def home( *cards: str ) -> str:
   return '<h1 id="events">What\'s happening</h1>' + ''.join( cards )


def database( path: Path, events: list[ Event ] ) -> Path:
   connection = sqlite3.connect( path )
   connection.execute(
      """   CREATE TABLE ZooEvent (
               NAME TEXT NOT NULL,
               LOCATION TEXT NOT NULL,
               DESCRIPTION TEXT NOT NULL,
               LINK TEXT NOT NULL,
               START_DATE TEXT NOT NULL,
               END_DATE TEXT,
               PRIMARY KEY (NAME, START_DATE)
            );
      """
   )

   for event in events:
      connection.execute(
         """   INSERT INTO ZooEvent (
                  NAME, LOCATION, DESCRIPTION, LINK, START_DATE, END_DATE
               ) VALUES (?, ?, ?, ?, ?, ?);
         """,
         (
            event.name,
            event.location,
            event.description,
            event.link,
            event.start_date,
            event.end_date,
         ),
      )

   connection.commit()
   connection.close()
   return path


def stored_rows( path: Path ) -> list[ ZooEventRow ]:
   connection = sqlite3.connect( path )
   rows = connection.execute(
      'SELECT NAME, START_DATE, END_DATE FROM ZooEvent ORDER BY NAME;'
   ).fetchall()
   connection.close()
   return [ ZooEventRow( *row ) for row in rows ]


def Test_Window_TestCardRange_ExpectThoseDates() -> None:
   found = WebsiteZooEvent.window(
      VETERANS_MILITARY_APPRECIATION_WEEK,
      'Sunday, November 8 Friday, November 13',
      '',
      TODAY,
   )

   assert found == DateSpan( start=date( 2026, 11, 8 ), end=date( 2026, 11, 13 ) )


def Test_Window_TestTitleSpan_ExpectTitleDates() -> None:
   found = WebsiteZooEvent.window(
      'Member Holiday Party - December 12-13 & 19-20',
      'Tickets on Sale Thursday, November 5!',
      '',
      TODAY,
   )

   assert found == DateSpan( start=date( 2026, 12, 12 ), end=date( 2026, 12, 20 ) )


def Test_Window_TestPageSeason_ExpectRolledEnd() -> None:
   found = WebsiteZooEvent.window(
      GLOW_IN_THE_WILD,
      GET_20_OFF_ALL_NOVEMBER_LONG,
      'Glow in the Wild runs from September 3 to January 3.',
      TODAY,
   )

   assert found == DateSpan( start=date( 2026, 9, 3 ), end=date( 2027, 1, 3 ) )


def Test_Window_TestCurrentPageRange_ExpectRangeContainingToday() -> None:
   found = WebsiteZooEvent.choose_range(
      f'Display Period: { DateValues.display_date_string( date( 2027, 4, 1 ) ) } – { DateValues.display_date_string( date( 2027, 4, 25 ) ) }. '
      f'Entry Period: { DateValues.display_date_string( date( 2026, 10, 6 ) ) } – { DateValues.display_date_string( date( 2026, 12, 7 ) ) }.',
      TODAY,
   )

   assert found == DateSpan( start=date( 2026, 10, 6 ), end=date( 2026, 12, 7 ) )


def Test_Read_TestIndexCard_ExpectSkipped() -> None:
   html = home(
      card( 'See All Upcoming Toronto Zoo Events & Programs', 'https://www.torontozoo.com/events/', '', '' ),
      '<article class="card-slider-item"><a href=""></a></article>',
   )

   assert WebsiteZooEvent.read( html, TODAY, {} ) == []


def Test_Limited_TestLongDescription_ExpectShortenedAtSentence() -> None:
   sentence = (
      'This two-day indoor/outdoor market showcases talented artisans, processors, and producers.'
   )
   description = (
      f'{ sentence } Food, crafts, and holiday gifts from local and surrounding '
      'communities fill the market for the whole family.'
   )

   shortened = WebsiteZooEvent.limited( description )

   assert len( description ) > WebsiteZooEvent.DESCRIPTION_LIMIT
   assert shortened == sentence


def Test_Limited_TestFirstSentenceOverLimit_ExpectThatSentence() -> None:
   sentence = ( 'A' * 170 ) + '.'
   description = f'{ sentence } More follows here.'

   assert WebsiteZooEvent.limited( description ) == sentence


def Test_CheckSchedules_TestUnreadableDates_ExpectReportedAndKept(
      tmp_path: Path ) -> None:
   path = database( tmp_path / 'animals.db', [
      Event(
         GLOW_IN_THE_WILD,
         '',
         STORED_DESCRIPTION,
         'https://www.torontozoo.com/glow',
         DATE_2026_09_02,
         DATE_2027_01_03,
      ),
   ] )
   html = home(
      card(
         GLOW_IN_THE_WILD,
         'https://www.torontozoo.com/glowinthewild',
         GET_20_OFF_ALL_NOVEMBER_LONG,
         JOURNEY_THROUGH_AN_ILLUMINATED_ANIMAL_LANTERN_EXPE,
      ),
      card(
         'Rain Barrel Art Project - Season 3',
         'https://www.torontozoo.com/rainbarrel',
         'Submissions Open Now!',
         'Calling all students.',
      ),
   )
   CheckReport.reset_fixed_count()

   issues = ZooEventChecker.check_schedules( path, TODAY, html, {} )

   assert issues == 1
   assert CheckReport.fixed_count == 0
   assert stored_rows( path ) == [
      ZooEventRow( GLOW_IN_THE_WILD, DATE_2026_09_02, DATE_2027_01_03 ),
   ]


def Test_CheckSchedules_TestMissingAndExtra_ExpectAddedAndRemoved(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   path = database( tmp_path / 'animals.db', [
      Event(
         'Glow in the Wild',
         '',
         STORED_DESCRIPTION,
         'https://www.torontozoo.com/glow',
         DATE_2026_09_02,
         DATE_2027_01_03,
      ),
      Event(
         MEMBER_MONDAYS,
         '',
         'Mondays',
         'https://www.torontozoo.com/membermondays',
         DATE_2026_08_02,
         DATE_2026_08_31,
      ),
   ] )
   html = home(
      card(
         GLOW_IN_THE_WILD,
         'https://www.torontozoo.com/glowinthewild',
         'September 3 to January 3',
         JOURNEY_THROUGH_AN_ILLUMINATED_ANIMAL_LANTERN_EXPE,
         '/!/img/event/26/glowthumb1080n.webp',
      ),
      card(
         VETERANS_MILITARY_APPRECIATION_WEEK,
         'https://www.torontozoo.com/events/veteran#evt',
         'Sunday, November 8<br>Friday, November 13',
         'Complimentary admission.',
         '/!/img/event/26/veterans.webp',
      ),
   )
   CheckReport.reset_fixed_count()
   monkeypatch.setattr( EventImageWriter, 'FOLDER', tmp_path )
   monkeypatch.setattr( WebsitePage, 'fetch_bytes', lambda url: thumbnail() )

   issues = ZooEventChecker.check_schedules( path, TODAY, html, {} )
   output = capsys.readouterr().out

   assert issues == 0
   assert CheckReport.fixed_count == 3
   description = JOURNEY_THROUGH_AN_ILLUMINATED_ANIMAL_LANTERN_EXPE
   added = CheckReport.text( 'checks.addedZooEvent' )

   assert 'Photo: https://www.torontozoo.com/!/img/event/26/glowthumb1080n.webp' in output
   assert output.index( description ) < output.index( added )
   assert stored_rows( path ) == [
      ZooEventRow( GLOW_IN_THE_WILD, DateValues.date_key_string( date( 2026, 9, 3 ) ), DATE_2027_01_03 ),
      ZooEventRow( MEMBER_MONDAYS, DATE_2026_08_02, DATE_2026_08_31 ),
      ZooEventRow( VETERANS_MILITARY_APPRECIATION_WEEK, DateValues.date_key_string( date( 2026, 11, 8 ) ), DateValues.date_key_string( date( 2026, 11, 13 ) ) ),
   ]
   glow = ( tmp_path / 'glow-in-the-wild.png' ).read_bytes()
   veterans = ( tmp_path / 'veterans-and-military-appreciation-week.png' ).read_bytes()
   assert glow.startswith( b'\x89PNG' )
   assert veterans == glow


@pytest.mark.parametrize(
   'card_date',
   [
      r'Thursday, December 31 Front Courtyard 11:00am - 1:00pm Free With Admission',
      r'December 31, 11 AM to 1 PM',
      r'December 31 11 - 1pm',
      r'December 31 at 11 a.m.',
   ],
)
def Test_Window_TestSingleDayWithTimes_ExpectSingleDay( card_date: str ) -> None:
   found = WebsiteZooEvent.window( r'Family Countdown', card_date, '', TODAY )

   assert found == DateSpan( start=date( 2026, 12, 31 ), end=date( 2026, 12, 31 ) )


def Test_Window_TestDateRangeWithTimes_ExpectDateRange() -> None:
   found = WebsiteZooEvent.window(
      r'New Year Celebration',
      r'December 30-31, 2026 10:00am - 2:00pm',
      '',
      TODAY,
   )

   assert found == DateSpan( start=date( 2026, 12, 30 ), end=date( 2026, 12, 31 ) )
