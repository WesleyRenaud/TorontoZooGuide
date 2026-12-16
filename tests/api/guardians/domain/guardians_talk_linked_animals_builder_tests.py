from __future__ import annotations

from api_test_support.request_connection_test_support import STUB_REQUEST_CONNECTION
from api_test_support.test_places import TestPlaces
import pytest

from api.guardians.data_access.guardians_talk_animal_provider import GuardiansTalkAnimalProvider
from api.guardians.data_access.guardians_talk_animal_record import GuardiansTalkAnimalRecord
from api.guardians.domain.guardians_talk_linked_animals_builder import GuardiansTalkLinkedAnimalsBuilder
from api.models.guardians_talk import GuardiansTalk
from api.models.guardians_talk_linked_animal import GuardiansTalkLinkedAnimal
from api.shared.enums.position import Position
from api.types import Types

AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
AMERICAS_PAVILION = TestPlaces.exhibits.AMERICAS_PAVILION
GOLDEN_LION_TAMARIN = 'Golden Lion Tamarin'
TWO_TOED_SLOTH = 'Two-Toed Sloth'
WHITE_FACED_SAKI = 'White-Faced Saki'

STATION_COORD = 0.0

AFRICAN_LION_TALK = TestPlaces.animals.AFRICAN_LION
NEW_WORLD_PRIMATES_TALK = 'New World Primates'
UNMAPPED_TALK = 'Unmapped Talk'


def _talk( name: str, location: str ) -> GuardiansTalk:
   return GuardiansTalk(
      name=name,
      location=location,
      x_coord=STATION_COORD,
      y_coord=STATION_COORD )


def _animal_links_by_talk() -> dict[ str, list[ GuardiansTalkAnimalRecord ] ]:
   return {
      AFRICAN_LION_TALK: [
         GuardiansTalkAnimalRecord(
            talk_name=AFRICAN_LION_TALK,
            location=AFRICA_SAVANNA,
            species=AFRICAN_LION_TALK,
            exhibit=AFRICA_SAVANNA ),
      ],
      NEW_WORLD_PRIMATES_TALK: [
         GuardiansTalkAnimalRecord(
            talk_name=NEW_WORLD_PRIMATES_TALK,
            location=AMERICAS_PAVILION,
            species=GOLDEN_LION_TAMARIN,
            exhibit=AMERICAS_PAVILION ),
         GuardiansTalkAnimalRecord(
            talk_name=NEW_WORLD_PRIMATES_TALK,
            location=AMERICAS_PAVILION,
            species=TWO_TOED_SLOTH,
            exhibit=AMERICAS_PAVILION ),
         GuardiansTalkAnimalRecord(
            talk_name=NEW_WORLD_PRIMATES_TALK,
            location=AMERICAS_PAVILION,
            species=WHITE_FACED_SAKI,
            exhibit=AMERICAS_PAVILION ),
      ],
   }


def Test_Attach_TestLinkedTalks_ExpectMappedLinkedAnimals(
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   links_by_talk = _animal_links_by_talk()

   def fetch_animal_links(
         _conn: Types.Connection,
         talk_name: str,
         **_kwargs: object ) -> list[ GuardiansTalkAnimalRecord ]:
      return links_by_talk.get( talk_name, [] )

   monkeypatch.setattr(
      GuardiansTalkAnimalProvider,
      'fetch_animal_links',
      fetch_animal_links )

   talks = GuardiansTalkLinkedAnimalsBuilder.attach(
      conn=STUB_REQUEST_CONNECTION,
      talks=[
         _talk( AFRICAN_LION_TALK, AFRICA_SAVANNA ),
         _talk( NEW_WORLD_PRIMATES_TALK, AMERICAS_PAVILION ),
         _talk( UNMAPPED_TALK, 'Nowhere' ),
      ] )

   assert talks[ Position.FIRST ].linked_animals == [
      GuardiansTalkLinkedAnimal(
         species=AFRICAN_LION_TALK,
         exhibit=AFRICA_SAVANNA ),
   ]
   assert talks[ Position.SECOND ].linked_animals == [
      GuardiansTalkLinkedAnimal(
         species=GOLDEN_LION_TAMARIN,
         exhibit=AMERICAS_PAVILION ),
      GuardiansTalkLinkedAnimal(
         species=TWO_TOED_SLOTH,
         exhibit=AMERICAS_PAVILION ),
      GuardiansTalkLinkedAnimal(
         species=WHITE_FACED_SAKI,
         exhibit=AMERICAS_PAVILION ),
   ]
   assert talks[ Position.THIRD ].linked_animals == []


def Test_Attach_TestMissingTalkName_ExpectEmptyLinkedAnimals() -> None:
   talk = GuardiansTalk(
      name='',
      location='Nowhere',
      x_coord=STATION_COORD,
      y_coord=STATION_COORD )

   talks = GuardiansTalkLinkedAnimalsBuilder.attach( conn=STUB_REQUEST_CONNECTION, talks=[ talk ] )

   assert talks[ Position.FIRST ].linked_animals == []
