from __future__ import annotations

from datetime import time

from api_test_support.test_places import TestPlaces

from api.animals.itinerary.itinerary_animals_builder import ItineraryAnimalsBuilder
from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.models.animal import Animal
from api.shared.date_values import DateValues
from api.shared.enums.position import Position

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICAN_PENGUIN = TestPlaces.animals.AFRICAN_PENGUIN
AFRICAN_RAINFOREST_PAVILION = TestPlaces.exhibits.AFRICAN_RAINFOREST_PAVILION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
INDO_MALAYA_OUTDOOR = TestPlaces.exhibits.INDO_MALAYA_OUTDOOR
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_10_08_AM = DateValues.display_time_string( time( 10, 8 ) )
WESTERN_LOWLAND_GORILLA = TestPlaces.animals.WESTERN_LOWLAND_GORILLA

def _animal(
      *,
      species: str,
      exhibit: str,
      enclosure_name: str | None = None,
      enclosure_type: str | None = None,
      x_coord: float | None = None,
      y_coord: float | None = None,
      likelihood: int | None = None ) -> Animal:
   return Animal(
      species=species,
      exhibit=exhibit,
      enclosure_name=enclosure_name,
      enclosure_type=enclosure_type,
      x_coord=x_coord,
      y_coord=y_coord,
      likelihood=likelihood )


def _saved_animal(
      *,
      species: str,
      exhibit: str,
      enclosure_name: str | None = None,
      old_likelihood: int | None = None,
      is_added: bool = False,
      covered_by_talk: bool = False,
      added_by_transportation: bool = False,
      transportation: str | None = None,
      start_time: str | None = None,
      end_time: str | None = None ) -> ItineraryAnimalRecord:
   return ItineraryAnimalRecord(
      species=species,
      exhibit=exhibit,
      enclosure_name=enclosure_name,
      old_likelihood=old_likelihood,
      new_likelihood=old_likelihood,
      is_added=is_added,
      covered_by_talk=covered_by_talk,
      added_by_transportation=added_by_transportation,
      transportation=transportation,
      start_time=start_time,
      end_time=end_time )


def Test_Build_TestEmptyInputs_ExpectEmpty() -> None:
   result = ItineraryAnimalsBuilder.build( [], [] )

   assert result == []


def Test_Build_TestFiltersToSavedSpots_ExpectOnlyMatchingAnimals() -> None:
   viewable_animals = [
      _animal( species=AFRICAN_LION, exhibit=AFRICA_SAVANNA ),
      _animal( species=AFRICAN_PENGUIN, exhibit=AFRICA_SAVANNA, enclosure_name=TestPlaces.enclosures.OUTDOOR ),
      _animal( species=TestPlaces.animals.MASAI_GIRAFFE, exhibit=AFRICA_SAVANNA ),
   ]
   saved_animals = [
      _saved_animal(
         species=AFRICAN_PENGUIN,
         exhibit=AFRICA_SAVANNA,
         enclosure_name=TestPlaces.enclosures.OUTDOOR ),
      _saved_animal(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA ),
   ]

   animals = ItineraryAnimalsBuilder.build( viewable_animals, saved_animals )

   assert { animal.species for animal in animals } == { AFRICAN_LION, AFRICAN_PENGUIN }


def Test_Build_TestSortsBySpecies_ExpectSortedOrder() -> None:
   viewable_animals = [
      _animal( species=AFRICAN_PENGUIN, exhibit=AFRICA_SAVANNA, enclosure_name=TestPlaces.enclosures.OUTDOOR ),
      _animal( species=AFRICAN_LION, exhibit=AFRICA_SAVANNA ),
   ]
   saved_animals = [
      _saved_animal(
         species=AFRICAN_PENGUIN,
         exhibit=AFRICA_SAVANNA,
         enclosure_name=TestPlaces.enclosures.OUTDOOR ),
      _saved_animal(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA ),
   ]

   animals = ItineraryAnimalsBuilder.build( viewable_animals, saved_animals )

   assert [ animal.species for animal in animals ] == sorted(
      [ animal.species for animal in animals ],
      key=str.lower,
   )


def Test_Build_TestSameSpeciesMultipleExhibits_ExpectBothRows() -> None:
   viewable_animals = [
      _animal( species=TestPlaces.animals.CHEETAH, exhibit=AFRICA_SAVANNA ),
      _animal( species=TestPlaces.animals.CHEETAH, exhibit=INDO_MALAYA_OUTDOOR ),
      _animal( species=AFRICAN_LION, exhibit=AFRICA_SAVANNA ),
   ]
   saved_animals = [
      _saved_animal( species=TestPlaces.animals.CHEETAH, exhibit=AFRICA_SAVANNA ),
      _saved_animal( species=TestPlaces.animals.CHEETAH, exhibit=INDO_MALAYA_OUTDOOR ),
   ]

   animals = ItineraryAnimalsBuilder.build( viewable_animals, saved_animals )

   assert [
      ( animal.species, animal.exhibit )
      for animal in animals
      if animal.species == TestPlaces.animals.CHEETAH
   ] == [
      ( TestPlaces.animals.CHEETAH, AFRICA_SAVANNA ),
      ( TestPlaces.animals.CHEETAH, INDO_MALAYA_OUTDOOR ),
   ]


def Test_Build_TestIndoorAndOutdoorGorillas_ExpectBothSpots() -> None:
   viewable_animals = [
      _animal(
         species=WESTERN_LOWLAND_GORILLA,
         exhibit=AFRICAN_RAINFOREST_PAVILION,
         enclosure_name=TestPlaces.enclosures.INDOOR,
         enclosure_type=TestPlaces.enclosures.INDOOR,
         x_coord=47.487,
         y_coord=62.703,
         likelihood=100 ),
      _animal(
         species=WESTERN_LOWLAND_GORILLA,
         exhibit=AFRICAN_RAINFOREST_PAVILION,
         enclosure_name=TestPlaces.enclosures.OUTDOOR,
         enclosure_type=TestPlaces.enclosures.OUTDOOR,
         x_coord=48.951,
         y_coord=59.856,
         likelihood=100 ),
      _animal( species=AFRICAN_LION, exhibit=AFRICA_SAVANNA ),
   ]
   saved_animals = [
      _saved_animal(
         species=WESTERN_LOWLAND_GORILLA,
         exhibit=AFRICAN_RAINFOREST_PAVILION,
         enclosure_name=TestPlaces.enclosures.INDOOR,
         old_likelihood=100 ),
      _saved_animal(
         species=WESTERN_LOWLAND_GORILLA,
         exhibit=AFRICAN_RAINFOREST_PAVILION,
         enclosure_name=TestPlaces.enclosures.OUTDOOR,
         old_likelihood=100 ),
   ]

   animals = ItineraryAnimalsBuilder.build( viewable_animals, saved_animals )

   gorillas = [
      animal
      for animal in animals
      if animal.species == WESTERN_LOWLAND_GORILLA
   ]

   assert sorted( [
      ( gorilla.exhibit, gorilla.enclosure_type, gorilla.x_coord, gorilla.y_coord )
      for gorilla in gorillas
   ] ) == [
      ( AFRICAN_RAINFOREST_PAVILION, TestPlaces.enclosures.INDOOR, 47.487, 62.703 ),
      ( AFRICAN_RAINFOREST_PAVILION, TestPlaces.enclosures.OUTDOOR, 48.951, 59.856 ),
   ]
   assert all( gorilla.likelihood == 100 for gorilla in gorillas )
   assert all( gorilla.old_likelihood == 100 for gorilla in gorillas )


def Test_Build_TestAppliesSavedSchedule_ExpectTimesAndFlags() -> None:
   viewable_animals = [
      _animal( species=AFRICAN_LION, exhibit=AFRICA_SAVANNA ),
   ]
   saved_animals = [
      _saved_animal(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         old_likelihood=80,
         is_added=True,
         covered_by_talk=True,
         added_by_transportation=True,
         transportation=TestPlaces.transportation.ZOOMMOBILE,
         start_time=TIME_10_00_AM,
         end_time=TIME_10_08_AM ),
   ]

   animals = ItineraryAnimalsBuilder.build( viewable_animals, saved_animals )

   lion = animals[ Position.FIRST ]
   assert lion.old_likelihood == 80
   assert lion.is_added is True
   assert lion.covered_by_talk is True
   assert lion.added_by_transportation is True
   assert lion.transportation == TestPlaces.transportation.ZOOMMOBILE
   assert lion.start_time == TIME_10_00_AM
   assert lion.end_time == TIME_10_08_AM


def Test_FindSavedAnimalForViewableAnimal_TestNoMatch_ExpectNone() -> None:
   animal = _animal( species=AFRICAN_LION, exhibit=AFRICA_SAVANNA )

   result = ItineraryAnimalsBuilder._find_saved_animal_for_viewable_animal( [], animal )

   assert result is None


def Test_ApplyOldLikelihood_TestNoSavedMatch_ExpectUnchanged() -> None:
   animal = _animal( species=AFRICAN_LION, exhibit=AFRICA_SAVANNA )

   ItineraryAnimalsBuilder._apply_old_likelihood( [ animal ], [] )

   assert animal.old_likelihood is None


def Test_ApplyIsAdded_TestNoSavedMatch_ExpectUnchanged() -> None:
   animal = _animal( species=AFRICAN_LION, exhibit=AFRICA_SAVANNA )

   ItineraryAnimalsBuilder._apply_is_added( [ animal ], [] )

   assert animal.is_added is False


def Test_ApplySchedule_TestNoSavedMatch_ExpectUnchanged() -> None:
   animal = _animal( species=AFRICAN_LION, exhibit=AFRICA_SAVANNA )

   ItineraryAnimalsBuilder._apply_schedule( [ animal ], [] )

   assert animal.start_time is None
   assert animal.end_time is None
   assert animal.covered_by_talk is False
   assert animal.added_by_transportation is False
   assert animal.transportation is None
