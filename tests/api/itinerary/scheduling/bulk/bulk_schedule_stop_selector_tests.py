from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_attraction_record import ItineraryAttractionRecord
from api.itinerary.data_access.itinerary_transportation_record import ItineraryTransportationRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.scheduling.bulk.bulk_schedule_stop_selector import BulkScheduleStopSelector
from api.shared.date_values import DateValues
from api.shared.enums.transportation_name import TransportationName

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICAN_PENGUIN = TestPlaces.animals.AFRICAN_PENGUIN
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
ALDABRA_TORTOISE = 'Aldabra Tortoise'
AUSTRALASIA_PAVILION = TestPlaces.exhibits.AUSTRALASIA_PAVILION
DATE_2026_06_20 = DateValues.date_key_string( date( 2026, 6, 20 ) )
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_10_08_AM = DateValues.display_time_string( time( 10, 8 ) )
TIME_11_00_AM = DateValues.display_time_string( time( 11, 0 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_9_00_AM = DateValues.display_time_string( time( 9, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )

CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL
AFRICAN_RAINFOREST_PAVILION = TestPlaces.exhibits.AFRICAN_RAINFOREST_PAVILION
ALDABRA_INDOOR_ENCLOSURE = 'Ring-Tailed Lemur Enclosure'


def _saved() -> SavedItinerary:
   return SavedItinerary(
      date_value=DATE_2026_06_20,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            old_likelihood=None,
            new_likelihood=100,
            start_time=TIME_10_00_AM,
            end_time=TIME_10_08_AM ),
         ItineraryAnimalRecord(
            species=TestPlaces.animals.CHEETAH,
            exhibit=TestPlaces.exhibits.INDO_MALAYA_OUTDOOR,
            old_likelihood=None,
            new_likelihood=100 ),
         ItineraryAnimalRecord(
            species=TestPlaces.animals.MASAI_GIRAFFE,
            exhibit=AFRICA_SAVANNA,
            enclosure_name=TestPlaces.enclosures.OUTDOOR,
            old_likelihood=None,
            new_likelihood=100,
            added_by_transportation=True ),
      ],
      attraction_rows=[
         ItineraryAttractionRecord(
            attraction=CAROUSEL,
            old_likelihood=None,
            new_likelihood=100 ),
      ],
      transportation_rows=[
         ItineraryTransportationRecord(
            transportation=TransportationName.ZOOMOBILE,
            old_likelihood=None,
            new_likelihood=100,
            added_as_attraction=True,
            start_time=TIME_11_00_AM,
            end_time=DateValues.display_time_string( time( 11, 20 ) ) ),
         ItineraryTransportationRecord(
            transportation=TransportationName.ZOOMOBILE,
            old_likelihood=None,
            new_likelihood=100,
            added_as_attraction=False ),
      ],
   )


def Test_Attractions_TestNone_ExpectEmpty() -> None:
   result = BulkScheduleStopSelector.attractions(
      None,
      only_previously_scheduled=False )

   assert result == []
   result = BulkScheduleStopSelector.stops(
      None,
      only_previously_scheduled=False )

   assert result == []


def Test_Attractions_TestAllVersusScheduledOnly_ExpectFiltered() -> None:
   saved = _saved()

   assert [
      attraction.attraction
      for attraction in BulkScheduleStopSelector.attractions(
         saved,
         only_previously_scheduled=False )
   ] == [ CAROUSEL ]
   result = BulkScheduleStopSelector.attractions(
      saved,
      only_previously_scheduled=True )

   assert result == []


def Test_Animals_TestScheduledOnly_ExpectTimedAnimals() -> None:
   assert [
      animal.species
      for animal in BulkScheduleStopSelector.animals(
         _saved(),
         only_previously_scheduled=True )
   ] == [ AFRICAN_LION ]


def Test_Animals_TestAllGuestAnimals_ExpectTransportationOnlyOmitted() -> None:
   assert [
      animal.species
      for animal in BulkScheduleStopSelector.animals(
         _saved(),
         only_previously_scheduled=False )
   ] == [ AFRICAN_LION, TestPlaces.animals.CHEETAH ]


def Test_Transportations_TestAttractionModeOnly_ExpectAttractionModeRows() -> None:
   assert [
      ( row.transportation, row.added_as_attraction )
      for row in BulkScheduleStopSelector.transportations(
         _saved(),
         only_previously_scheduled=False )
   ] == [ ( TransportationName.ZOOMOBILE, True ) ]


def Test_TransitTransportations_TestTransitMode_ExpectTransitRows() -> None:
   assert [
      ( row.transportation, row.added_as_attraction )
      for row in BulkScheduleStopSelector.transit_transportations( _saved() )
   ] == [ ( TransportationName.ZOOMOBILE, False ) ]


def Test_StopsMatchingPrevious_TestPreviouslyScheduledSpecies_ExpectPostSaveRows() -> None:
   before = SavedItinerary(
      date_value=DATE_2026_06_20,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=ALDABRA_TORTOISE,
            exhibit=AUSTRALASIA_PAVILION,
            enclosure_name=TestPlaces.enclosures.OUTDOOR,
            old_likelihood=None,
            new_likelihood=100,
            start_time=TIME_10_00_AM,
            end_time=TIME_10_08_AM ),
      ],
   )
   after = SavedItinerary(
      date_value=DATE_2026_06_20,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=ALDABRA_TORTOISE,
            exhibit=AUSTRALASIA_PAVILION,
            enclosure_name=TestPlaces.enclosures.INDOOR,
            old_likelihood=None,
            new_likelihood=100 ),
      ],
   )

   stops = BulkScheduleStopSelector.stops_matching_previous( before, after )

   assert [
      ( animal.species, animal.enclosure_name )
      for animal in stops
   ] == [ ( ALDABRA_TORTOISE, TestPlaces.enclosures.INDOOR ) ]


def Test_StopsMatchingPrevious_TestLionScheduledPenguinNot_ExpectLionOnly() -> None:
   before = SavedItinerary(
      date_value=DATE_2026_06_20,
      arrival_time=TIME_9_00_AM,
      departure_time=TIME_5_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            old_likelihood=None,
            new_likelihood=100,
            start_time=TIME_10_00_AM,
            end_time=TIME_10_08_AM ),
         ItineraryAnimalRecord(
            species=AFRICAN_PENGUIN,
            exhibit=AFRICA_SAVANNA,
            enclosure_name=TestPlaces.enclosures.OUTDOOR,
            old_likelihood=None,
            new_likelihood=100 ),
      ],
   )
   after = SavedItinerary(
      date_value=DATE_2026_06_20,
      arrival_time=TIME_9_00_AM,
      departure_time=TIME_5_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            old_likelihood=None,
            new_likelihood=100 ),
         ItineraryAnimalRecord(
            species=AFRICAN_PENGUIN,
            exhibit=AFRICA_SAVANNA,
            enclosure_name=TestPlaces.enclosures.OUTDOOR,
            old_likelihood=None,
            new_likelihood=100 ),
      ],
   )

   stops = BulkScheduleStopSelector.stops_matching_previous( before, after )

   assert [ animal.species for animal in stops ] == [ AFRICAN_LION ]


def Test_StopsMatchingPrevious_TestAldabraRainforestOutdoorToIndoor_ExpectIndoorRow() -> None:
   before = SavedItinerary(
      date_value=DateValues.date_key_string( date( 2026, 7, 19 ) ),
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=ALDABRA_TORTOISE,
            exhibit=AFRICAN_RAINFOREST_PAVILION,
            enclosure_name=TestPlaces.enclosures.OUTDOOR,
            old_likelihood=None,
            new_likelihood=100,
            start_time=TIME_10_00_AM,
            end_time=TIME_10_08_AM,
         ),
      ],
   )
   after = SavedItinerary(
      date_value=DateValues.date_key_string( date( 2026, 7, 20 ) ),
      arrival_time=TIME_11_00_AM,
      departure_time=TIME_5_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=ALDABRA_TORTOISE,
            exhibit=AFRICAN_RAINFOREST_PAVILION,
            enclosure_name=ALDABRA_INDOOR_ENCLOSURE,
            old_likelihood=None,
            new_likelihood=100,
         ),
      ],
   )

   stops = BulkScheduleStopSelector.stops_matching_previous( before, after )

   assert [
      ( animal.species, animal.enclosure_name )
      for animal in stops
   ] == [ ( ALDABRA_TORTOISE, ALDABRA_INDOOR_ENCLOSURE ) ]


def Test_Stops_TestClearedAttractionSchedule_ExpectCarouselStillSelected() -> None:
   saved = SavedItinerary(
      date_value=DATE_2026_06_20,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            old_likelihood=None,
            new_likelihood=100,
            start_time=TIME_10_00_AM,
            end_time=TIME_10_08_AM ),
      ],
      attraction_rows=[
         ItineraryAttractionRecord(
            attraction=CAROUSEL,
            old_likelihood=None,
            new_likelihood=100 ),
      ],
   )

   stops = BulkScheduleStopSelector.stops(
      saved,
      only_previously_scheduled=False )

   assert [
      attraction.attraction
      for attraction in BulkScheduleStopSelector.attractions(
         saved,
         only_previously_scheduled=False )
   ] == [ CAROUSEL ]
   result = BulkScheduleStopSelector.attractions(
      saved,
      only_previously_scheduled=True )

   assert result == []
   assert len( stops ) == 2


def Test_Stops_TestAllGuestStops_ExpectAnimalsAttractionsAndTransportation() -> None:
   stops = BulkScheduleStopSelector.stops(
      _saved(),
      only_previously_scheduled=False )

   assert [
      ( getattr( stop, 'species', None ), getattr( stop, 'attraction', None ), getattr( stop, 'transportation', None ) )
      for stop in stops
   ] == [
      ( AFRICAN_LION, None, None ),
      ( TestPlaces.animals.CHEETAH, None, None ),
      ( None, CAROUSEL, None ),
      ( None, TransportationName.ZOOMOBILE, TransportationName.ZOOMOBILE ),
   ]


def Test_Transportations_TestScheduledOnly_ExpectTimedRows() -> None:
   assert [
      row.transportation
      for row in BulkScheduleStopSelector.transportations(
         _saved(),
         only_previously_scheduled=True )
   ] == [ TransportationName.ZOOMOBILE ]


def Test_TransitTransportations_TestNone_ExpectEmpty() -> None:
   result = BulkScheduleStopSelector.transit_transportations( None )

   assert result == []


def Test_StopsMatchingPrevious_TestNoneBeforeClear_ExpectEmpty() -> None:
   result = BulkScheduleStopSelector.stops_matching_previous(
      None,
      _saved(),
   )

   assert result == []
