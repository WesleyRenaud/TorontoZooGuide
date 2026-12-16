from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.data_access.itinerary_event_record import ItineraryEventRecord
from api.itinerary.validation.itinerary_visit_window_content_builder import ItineraryVisitWindowContentBuilder
from api.models.guardians_talk_diff import GuardiansTalkDiff
from api.models.wild_encounter_diff import WildEncounterDiff
from api.shared.date_values import DateValues
from api.shared.enums import ItineraryEventType
from api.shared.enums.position import Position

TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_11_00_AM = DateValues.display_time_string( time( 11, 0 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )

def Test_FilterGuardiansTalks_TestOutsideArrival_ExpectDropped() -> None:
   outside_talk = GuardiansTalkDiff(
      name=TestPlaces.animals.GREVYS_ZEBRA,
      is_deleted=False,
      start_time=DateValues.display_time_string( time( 9, 0 ) ),
      end_time=DateValues.display_time_string( time( 9, 30 ) ) )
   inside_talk = GuardiansTalkDiff(
      name=TestPlaces.animals.AFRICAN_LION,
      is_deleted=False,
      start_time=TIME_11_00_AM,
      end_time=DateValues.display_time_string( time( 11, 30 ) ) )
   talks = [ outside_talk, inside_talk ]
   arrival_time = TIME_10_00_AM
   departure_time = TIME_5_00_PM

   kept = ItineraryVisitWindowContentBuilder.filter_guardians_talks(
      talks,
      arrival_time=arrival_time,
      departure_time=departure_time )

   assert [ talk.name for talk in kept ] == [ inside_talk.name ]


def Test_FilterWildEncounters_TestOutsideDeparture_ExpectDropped() -> None:
   inside_encounter = WildEncounterDiff(
      name=TestPlaces.exhibits.AFRICAN_RAINFOREST,
      is_deleted=False,
      start_time=TIME_11_00_AM,
      end_time=DateValues.display_time_string( time( 11, 45 ) ) )
   outside_encounter = WildEncounterDiff(
      name='Kangaroo',
      is_deleted=False,
      start_time=DateValues.display_time_string( time( 16, 30 ) ),
      end_time=DateValues.display_time_string( time( 17, 15 ) ) )
   encounters = [ inside_encounter, outside_encounter ]
   arrival_time = TIME_10_00_AM
   departure_time = TIME_5_00_PM

   kept = ItineraryVisitWindowContentBuilder.filter_wild_encounters(
      encounters,
      arrival_time=arrival_time,
      departure_time=departure_time )

   assert [ encounter.name for encounter in kept ] == [ inside_encounter.name ]


def Test_EventsFromSavedRows_TestSavedRows_ExpectSkipsArrivalDepartureAndOutsideWindow() -> None:
   arrival_time = TIME_10_00_AM
   departure_time = TIME_5_00_PM
   lunch = ItineraryEventRecord(
      event_type=ItineraryEventType.LUNCH,
      start_time=DateValues.display_time_string( time( 12, 0 ) ),
      end_time=DateValues.display_time_string( time( 12, 30 ) ) )
   rows = [
      ItineraryEventRecord(
         event_type=ItineraryEventType.ARRIVAL,
         start_time=arrival_time,
         end_time=arrival_time ),
      lunch,
      ItineraryEventRecord(
         event_type=ItineraryEventType.LUNCH,
         start_time=DateValues.display_time_string( time( 17, 30 ) ),
         end_time=DateValues.display_time_string( time( 18, 0 ) ) ),
   ]

   events = ItineraryVisitWindowContentBuilder.events_from_saved_rows(
      rows,
      arrival_time=arrival_time,
      departure_time=departure_time )

   assert [
      ( event.event_type, event.start_time, event.end_time )
      for event in events
   ] == [
      ( lunch.event_type, lunch.start_time, lunch.end_time ),
   ]
   assert events[ Position.FIRST ].event_type == lunch.event_type
