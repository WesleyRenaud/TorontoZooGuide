from __future__ import annotations

from datetime import date

from api.models.event import Event
from api.shared.date_values import DateValues


EVENT_NAME = 'Conservation Carousel Ride Night'
EVENT_LOCATION = 'Front Courtyard'
EVENT_DESCRIPTION = 'Evening carousel rides for a special cause.'
EVENT_LINK = 'https://www.torontozoo.com/events/carousel-night'
EVENT_START_DATE = DateValues.date_key_string( date( 2026, 6, 15 ) )
EVENT_END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )


def Test_ToDict_TestEventFields_ExpectFrontendShape() -> None:
   event = Event(
      name=EVENT_NAME,
      location=EVENT_LOCATION,
      description=EVENT_DESCRIPTION,
      link=EVENT_LINK,
      start_date=EVENT_START_DATE,
      end_date=EVENT_END_DATE )

   result = event.to_dict()

   assert result[ 'name' ] == event.name
   assert result[ 'location' ] == event.location
   assert result[ 'description' ] == event.description
   assert result[ 'link' ] == event.link
   assert result[ 'start_date' ] == event.start_date
   assert result[ 'end_date' ] == event.end_date
