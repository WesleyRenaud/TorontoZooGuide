from __future__ import annotations

from datetime import time

from api.itinerary.data_access.itinerary_wild_encounter_record import ItineraryWildEncounterRecord
from api.models.wild_encounter import WildEncounter
from api.shared.date_values import DateValues
from api.shared.enums.position import Position
from api.wild_encounters.itinerary.itinerary_wild_encounters_builder import ItineraryWildEncountersBuilder

TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_10_20_AM = DateValues.display_time_string( time( 10, 20 ) )
TIME_1_00_PM = DateValues.display_time_string( time( 13, 0 ) )
TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )

BEAVER = 'Canadian Beaver Encounter'
OTTER = 'Otter Encounter'
SAVED_START = DateValues.display_time_string( time( 11, 0 ) )
SAVED_END = DateValues.add_minutes_to_time( SAVED_START, 30 )

def _wild_encounter(
      name: str,
      *,
      start_time: str | None = None,
      end_time: str | None = None,
      is_deleted: bool = False ) -> WildEncounter:
   return WildEncounter(
      name=name,
      meeting_spot='Meeting Spot',
      link='https://example.com',
      start_time=start_time,
      end_time=end_time,
      is_deleted=is_deleted )

def _saved_wild_encounter(
      *,
      wild_encounter: str,
      start_time: str | None = None,
      end_time: str | None = None,
      is_deleted: bool = False ) -> ItineraryWildEncounterRecord:
   return ItineraryWildEncounterRecord(
      wild_encounter=wild_encounter,
      start_time=start_time,
      end_time=end_time,
      is_deleted=is_deleted )

def Test_Build_TestMatchingSaved_ExpectTimesAndDeletedCopied() -> None:
   encounters = [ _wild_encounter( BEAVER ) ]
   saved = [
      _saved_wild_encounter(
         wild_encounter=BEAVER,
         start_time=SAVED_START,
         end_time=SAVED_END,
         is_deleted=True ),
   ]

   result = ItineraryWildEncountersBuilder.build( encounters, saved )

   assert result[ Position.FIRST ].start_time == SAVED_START
   assert result[ Position.FIRST ].end_time == SAVED_END
   assert result[ Position.FIRST ].is_deleted is True


def Test_Build_TestNoMatch_ExpectUnchanged() -> None:
   encounters = [
      _wild_encounter(
         OTTER,
         start_time=TIME_10_00_AM,
         end_time=TIME_10_20_AM,
         is_deleted=False ),
   ]
   saved = [
      _saved_wild_encounter(
         wild_encounter=BEAVER,
         start_time=SAVED_START,
         end_time=SAVED_END,
         is_deleted=True ),
   ]

   result = ItineraryWildEncountersBuilder.build( encounters, saved )

   assert result[ Position.FIRST ].name == OTTER
   assert result[ Position.FIRST ].start_time == TIME_10_00_AM
   assert result[ Position.FIRST ].end_time == TIME_10_20_AM
   assert result[ Position.FIRST ].is_deleted is False


def Test_Build_TestSortsByNameAndStartTime_ExpectOrdered() -> None:
   encounters = [
      _wild_encounter( OTTER, start_time=TIME_2_00_PM ),
      _wild_encounter( BEAVER, start_time=TIME_1_00_PM ),
      _wild_encounter( BEAVER, start_time=SAVED_START ),
   ]

   result = ItineraryWildEncountersBuilder.build( encounters, [] )

   assert [ ( encounter.name, encounter.start_time ) for encounter in result ] == [
      ( BEAVER, SAVED_START ),
      ( BEAVER, TIME_1_00_PM ),
      ( OTTER, TIME_2_00_PM ),
   ]
