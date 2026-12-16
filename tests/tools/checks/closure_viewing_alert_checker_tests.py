from __future__ import annotations

from datetime import date
from pathlib import Path
import sqlite3
from typing import NamedTuple

from api_test_support.test_places import TestPlaces
import pytest

from api.animals.domain.animal_species_exhibit import AnimalSpeciesExhibit
from api.animals.domain.temporary_off_display_animal import TemporaryOffDisplayAnimal
from api.animals.status.animal_viewing_alert import AnimalViewingAlert
from api.models import Update
from api.shared.date_values import DateValues
from api.updates.domain.update_type import UpdateType
from tools.checks.animal_detail_image import AnimalDetailImage
from tools.checks.check_report import CheckReport
from tools.checks.closure_viewing_alert import ClosureViewingAlert
from tools.checks.closure_viewing_alert_checker import ClosureViewingAlertChecker
from tools.checks.paths import Paths
from tools.checks.viewing_alert_sentence import ViewingAlertSentence
from tools.checks.viewing_alert_sentence_builder import ViewingAlertSentenceBuilder

AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
DATE_2026_05_02 = DateValues.date_key_string( date( 2026, 5, 2 ) )
DATE_2026_05_08 = DateValues.date_key_string( date( 2026, 5, 8 ) )
DATE_2026_07_09 = DateValues.date_key_string( date( 2026, 7, 9 ) )
DATE_2026_11_01 = DateValues.date_key_string( date( 2026, 11, 1 ) )
DATE_2026_11_12 = DateValues.date_key_string( date( 2026, 11, 12 ) )
DATE_2026_11_13 = DateValues.date_key_string( date( 2026, 11, 13 ) )
DATE_2026_12_09 = DateValues.date_key_string( date( 2026, 12, 9 ) )
DATE_2026_12_13 = DateValues.date_key_string( date( 2026, 12, 13 ) )
DATE_2026_12_14 = DateValues.date_key_string( date( 2026, 12, 14 ) )
EURASIA_WILDS = TestPlaces.exhibits.EURASIA_WILDS
INDO_MALAYA_PAVILION = TestPlaces.exhibits.INDO_MALAYA_PAVILION
OLD_SENTENCE = 'Old sentence.'
PEMBA_IS_MOVING_TO_A_NEW_ZOO = 'Pemba is moving to a new zoo.'
PEMBA_THE_SNOW_LEOPARD_IS_MOVING_TO_A_NEW_ZOO = 'Pemba the snow leopard is moving to a new zoo.'
POLAR_BEAR = 'Polar Bear'
RED_PANDA = TestPlaces.animals.RED_PANDA
REMOVED_THE_VIEWING_ALERT = 'Removed the viewing alert.'
SHE_CAN_BE_SEEN_THROUGH_MAY_8 = 'She can be seen through May 8.'
SNOW_LEOPARD = TestPlaces.animals.SNOW_LEOPARD
SUMATRAN_ORANGUTAN = TestPlaces.animals.SUMATRAN_ORANGUTAN
THE_POLAR_BEAR_HABITAT_IS_CLOSED = 'The polar bear habitat is closed.'
THE_POLAR_BEAR_IS_TEMPORARILY_OFF_DISPLAY_AT_TUNDR = 'The polar bear is temporarily off display at Tundra Trek.'
THE_POLAR_BEAR_UNDERWATER_VIEWING_AREA_IS_CLOSED = 'The polar bear underwater viewing area is closed.'
THE_POOL_IS_STILL_OPEN = 'The pool is still open.'
TUNDRA_TREK = TestPlaces.exhibits.TUNDRA_TREK
UNDERWATER_VIEWING_IS_CLOSED = 'Underwater viewing is closed.'
UPDATED_THE_VIEWING_ALERT = 'Updated the viewing alert.'

class StoredAlert( NamedTuple ):
   species: str
   exhibit: str
   message: str
   end_date: str | None


TODAY = date( 2026, 11, 13 )
SENTENCE = 'The polar bears can be seen in the pool at Tundra Trek. Underwater viewing is closed.'
SCHEMA = """
CREATE TABLE ZooUpdate (
   TITLE TEXT NOT NULL,
   DESCRIPTION TEXT NOT NULL,
   UPDATE_TYPE TEXT NOT NULL,
   START_DATE TEXT NOT NULL,
   END_DATE TEXT,
   PRIMARY KEY (TITLE, START_DATE)
);

CREATE TABLE Enclosure (
   SPECIES TEXT,
   EXHIBIT TEXT
);

CREATE TABLE EnclosureViewing (
   SPECIES TEXT,
   EXHIBIT TEXT,
   NAME TEXT
);

CREATE TABLE AnimalStatus (
   SPECIES TEXT,
   EXHIBIT TEXT,
   IS_OFF_DISPLAY INTEGER,
   OFF_DISPLAY_FOR_SEASON INTEGER,
   VIEWING_SCOPE TEXT,
   OFF_DISPLAY_START TEXT,
   OFF_DISPLAY_END TEXT,
   CLOSURE_UPDATE_TITLE TEXT,
   CLOSURE_UPDATE_START TEXT
);

CREATE TABLE AnimalViewingAlert (
   SPECIES TEXT NOT NULL,
   EXHIBIT TEXT NOT NULL,
   ALERT_MESSAGE TEXT NOT NULL,
   ALERT_START_DATE TEXT,
   ALERT_END_DATE TEXT,
   PRIMARY KEY (SPECIES, EXHIBIT)
);
"""


def notice(
      title: str,
      description: str,
      start: str,
      end: str | None,
      update_type: str = UpdateType.CLOSURE.value ) -> Update:
   return Update( title, description, update_type, start, end )


def home( species: str, exhibit: str ) -> AnimalSpeciesExhibit:
   return AnimalSpeciesExhibit( species=species, exhibit=exhibit )


def away( species: str, exhibit: str ) -> TemporaryOffDisplayAnimal:
   return TemporaryOffDisplayAnimal(
      species=species,
      exhibit=exhibit,
      viewing_scope='',
      start=date( 2026, 11, 1 ),
      end=date( 2026, 11, 30 ),
      closure_update_title=None,
      closure_update_start=None,
   )


def database( path: Path ) -> None:
   connection = sqlite3.connect( path )
   connection.executescript( SCHEMA )
   connection.commit()
   connection.close()


def insert_closure(
      path: Path,
      title: str,
      description: str,
      start: str,
      end: str | None,
      update_type: str = UpdateType.CLOSURE.value ) -> None:
   connection = sqlite3.connect( path )
   connection.execute(
      """   INSERT INTO ZooUpdate (
               TITLE, DESCRIPTION, UPDATE_TYPE, START_DATE, END_DATE
            ) VALUES (?, ?, ?, ?, ?)
      """,
      ( title, description, update_type, start, end ),
   )
   connection.commit()
   connection.close()


def insert_home( path: Path, species: str, exhibit: str ) -> None:
   connection = sqlite3.connect( path )
   connection.execute(
      'INSERT INTO Enclosure ( SPECIES, EXHIBIT ) VALUES (?, ?)',
      ( species, exhibit ),
   )
   connection.commit()
   connection.close()


def insert_away( path: Path, species: str, exhibit: str ) -> None:
   connection = sqlite3.connect( path )
   connection.execute(
      f"""   INSERT INTO AnimalStatus (
               SPECIES, EXHIBIT, IS_OFF_DISPLAY, OFF_DISPLAY_FOR_SEASON,
               VIEWING_SCOPE, OFF_DISPLAY_START, OFF_DISPLAY_END,
               CLOSURE_UPDATE_TITLE, CLOSURE_UPDATE_START
            ) VALUES (?, ?, 1, 0, '', '{ DateValues.date_key_string( date( 2026, 11, 1 ) ) }', '{ DateValues.date_key_string( date( 2026, 11, 30 ) ) }', NULL, NULL)
      """,
      ( species, exhibit ),
   )
   connection.commit()
   connection.close()


def insert_alert( path: Path, message: str, end: str ) -> None:
   insert_viewing_alert( path, POLAR_BEAR, TUNDRA_TREK, message, DATE_2026_07_09, end )


def insert_viewing_alert(
      path: Path,
      species: str,
      exhibit: str,
      message: str,
      start: str,
      end: str | None ) -> None:
   connection = sqlite3.connect( path )
   connection.execute(
      """   INSERT INTO AnimalViewingAlert (
               SPECIES, EXHIBIT, ALERT_MESSAGE, ALERT_START_DATE, ALERT_END_DATE
            ) VALUES (?, ?, ?, ?, ?)
      """,
      ( species, exhibit, message, start, end ),
   )
   connection.commit()
   connection.close()


def stored_alerts( path: Path ) -> list[ StoredAlert ]:
   connection = sqlite3.connect( path )
   loaded = connection.execute(
      """   SELECT SPECIES, EXHIBIT, ALERT_MESSAGE, ALERT_END_DATE
            FROM AnimalViewingAlert
            ORDER BY SPECIES, EXHIBIT
      """
   ).fetchall()
   connection.close()
   return [ StoredAlert( *row ) for row in loaded ]


def written_sentence(
      cls: type,
      species: str,
      exhibit: str,
      off_display: bool,
      scope: str,
      title: str,
      description: str,
      enclosures: list[ str ],
      closed: list[ str ] ) -> ViewingAlertSentence:
   return ViewingAlertSentence( SENTENCE )


def Test_Choose_TestOneHome_ExpectThatExhibit() -> None:
   alerts = ClosureViewingAlert.choose(
      [ notice(
         THE_POLAR_BEAR_UNDERWATER_VIEWING_AREA_IS_CLOSED,
         THE_POOL_IS_STILL_OPEN,
         DATE_2026_07_09,
         DATE_2026_12_13,
      ) ],
      [ home( POLAR_BEAR, TUNDRA_TREK ) ],
      [],
      [],
      TODAY,
   )

   assert len( alerts ) == 1
   assert alerts[ 0 ].exhibit == TUNDRA_TREK
   assert alerts[ 0 ].off_display == False
   assert alerts[ 0 ].replacing == False
   assert alerts[ 0 ].end == date( 2026, 12, 13 )


def Test_Choose_TestCafeNamedInClosure_ExpectNoAnimal() -> None:
   alerts = ClosureViewingAlert.choose(
      [ notice(
         'Wednesday, December 9',
         'The nearest alternative washrooms are located at the Caribou Café. '
         'The washrooms will close early at 1:00pm.',
         DATE_2026_12_09,
         DATE_2026_12_09,
      ) ],
      [ home( 'Caribou', TUNDRA_TREK ) ],
      [],
      [],
      TODAY,
   )

   assert alerts == []


def Test_Choose_TestCaribouHabitat_ExpectSpecies() -> None:
   alerts = ClosureViewingAlert.choose(
      [ notice(
         'The caribou habitat is closed.',
         '',
         DATE_2026_12_09,
         DATE_2026_12_09,
      ) ],
      [ home( 'Caribou', TUNDRA_TREK ) ],
      [],
      [],
      TODAY,
   )

   assert len( alerts ) == 1
   assert alerts[ 0 ].species == 'Caribou'
   assert alerts[ 0 ].exhibit == TUNDRA_TREK


def Test_Choose_TestFormerHabitat_ExpectCurrentExhibit() -> None:
   alerts = ClosureViewingAlert.choose(
      [ notice(
         'Eurasia Wilds Loop Pathway Closure',
         'A portion of the pathway between the former red panda habitat and the camels is closed due to construction.',
         DATE_2026_11_12,
         DATE_2026_12_13,
      ) ],
      [ home( RED_PANDA, AFRICA_SAVANNA ) ],
      [],
      [],
      TODAY,
   )

   assert len( alerts ) == 1
   assert alerts[ 0 ].species == RED_PANDA
   assert alerts[ 0 ].exhibit == AFRICA_SAVANNA
   assert alerts[ 0 ].off_display == False
   assert alerts[ 0 ].scope == ''


def Test_Choose_TestPluralName_ExpectSpecies() -> None:
   alerts = ClosureViewingAlert.choose(
      [ notice(
         'The polar bears are closed indoors.',
         '',
         DATE_2026_11_13,
         DATE_2026_12_13,
      ) ],
      [ home( POLAR_BEAR, TUNDRA_TREK ) ],
      [],
      [],
      TODAY,
   )

   assert [ alert.species for alert in alerts ] == [ POLAR_BEAR ]


def Test_Choose_TestNamedExhibit_ExpectNamedExhibit() -> None:
   alerts = ClosureViewingAlert.choose(
      [ notice(
         'The Tundra Trek polar bear habitat is closed.',
         '',
         DATE_2026_11_13,
         DATE_2026_12_13,
      ) ],
      [
         home( POLAR_BEAR, TUNDRA_TREK ),
         home( POLAR_BEAR, EURASIA_WILDS ),
      ],
      [],
      [],
      TODAY,
   )

   assert [ alert.exhibit for alert in alerts ] == [ TUNDRA_TREK ]


def Test_Choose_TestSeveralHomes_ExpectNoAlert() -> None:
   alerts = ClosureViewingAlert.choose(
      [ notice(
         THE_POLAR_BEAR_HABITAT_IS_CLOSED,
         '',
         DATE_2026_11_13,
         DATE_2026_12_13,
      ) ],
      [
         home( POLAR_BEAR, TUNDRA_TREK ),
         home( POLAR_BEAR, EURASIA_WILDS ),
      ],
      [],
      [],
      TODAY,
   )

   assert alerts == []


def Test_Choose_TestTemporarilyOffDisplay_ExpectOffDisplayExhibit() -> None:
   alerts = ClosureViewingAlert.choose(
      [ notice(
         THE_POLAR_BEAR_HABITAT_IS_CLOSED,
         '',
         DATE_2026_11_13,
         DATE_2026_12_13,
      ) ],
      [
         home( POLAR_BEAR, TUNDRA_TREK ),
         home( POLAR_BEAR, EURASIA_WILDS ),
      ],
      [ away( POLAR_BEAR, TUNDRA_TREK ) ],
      [],
      TODAY,
   )

   assert len( alerts ) == 1
   assert alerts[ 0 ].exhibit == TUNDRA_TREK
   assert alerts[ 0 ].off_display == True


def Test_Choose_TestLaterClosure_ExpectLaterWindow() -> None:
   alerts = ClosureViewingAlert.choose(
      [
         notice(
            'Indoor viewing is closed.',
            'The polar bear pool is still open.',
            DATE_2026_07_09,
            DATE_2026_11_13,
         ),
         notice(
            UNDERWATER_VIEWING_IS_CLOSED,
            'The polar bear can be seen in the pool.',
            DATE_2026_11_13,
            DATE_2026_12_13,
         ),
      ],
      [ home( POLAR_BEAR, TUNDRA_TREK ) ],
      [],
      [],
      TODAY,
   )

   assert len( alerts ) == 1
   assert alerts[ 0 ].title == UNDERWATER_VIEWING_IS_CLOSED
   assert alerts[ 0 ].end == date( 2026, 12, 13 )


def Test_Choose_TestDeparture_ExpectNoAlert() -> None:
   alerts = ClosureViewingAlert.choose(
      [ notice(
         PEMBA_THE_SNOW_LEOPARD_IS_MOVING_TO_A_NEW_ZOO,
         SHE_CAN_BE_SEEN_THROUGH_MAY_8,
         DATE_2026_05_02,
         DATE_2026_05_08,
         UpdateType.DEPARTURE.value,
      ) ],
      [ home( SNOW_LEOPARD, EURASIA_WILDS ) ],
      [],
      [],
      TODAY,
   )

   assert alerts == []


def Test_Choose_TestStoredAlert_ExpectReplacing() -> None:
   alerts = ClosureViewingAlert.choose(
      [ notice(
         THE_POLAR_BEAR_UNDERWATER_VIEWING_AREA_IS_CLOSED,
         '',
         DATE_2026_07_09,
         DATE_2026_12_13,
      ) ],
      [ home( POLAR_BEAR, TUNDRA_TREK ) ],
      [],
      [ AnimalViewingAlert(
         POLAR_BEAR,
         TUNDRA_TREK,
         DATE_2026_07_09,
         DATE_2026_12_13,
         OLD_SENTENCE,
      ) ],
      TODAY,
   )

   assert len( alerts ) == 1
   assert alerts[ 0 ].replacing == True


def Test_CheckSchedules_TestClosureNamesAnimal_ExpectAlert(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_home( database_path, POLAR_BEAR, TUNDRA_TREK )
   insert_closure(
      database_path,
      THE_POLAR_BEAR_UNDERWATER_VIEWING_AREA_IS_CLOSED,
      THE_POOL_IS_STILL_OPEN,
      DATE_2026_07_09,
      DATE_2026_12_13,
   )
   monkeypatch.setattr( ViewingAlertSentenceBuilder, 'write', classmethod( written_sentence ) )
   CheckReport.reset_fixed_count()

   result = ClosureViewingAlertChecker.check_schedules( database_path, TODAY )

   assert result == 0
   assert CheckReport.fixed_count == 1
   output = capsys.readouterr().out
   assert 'Set the viewing alert.' in output
   assert SENTENCE in output
   photo = AnimalDetailImage.source( TUNDRA_TREK, POLAR_BEAR )

   if ( Paths.ROOT / photo ).is_file():
      assert photo in output
   assert stored_alerts( database_path ) == [
      StoredAlert( POLAR_BEAR, TUNDRA_TREK, SENTENCE, DATE_2026_12_13 ),
   ]


def Test_CheckSchedules_TestDifferentSentence_ExpectUpdatedAlert(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_home( database_path, POLAR_BEAR, TUNDRA_TREK )
   insert_closure(
      database_path,
      THE_POLAR_BEAR_UNDERWATER_VIEWING_AREA_IS_CLOSED,
      THE_POOL_IS_STILL_OPEN,
      DATE_2026_07_09,
      DATE_2026_12_13,
   )
   insert_alert( database_path, OLD_SENTENCE, DATE_2026_12_13 )
   monkeypatch.setattr( ViewingAlertSentenceBuilder, 'write', classmethod( written_sentence ) )
   CheckReport.reset_fixed_count()

   result = ClosureViewingAlertChecker.check_schedules( database_path, TODAY )

   assert result == 0
   assert UPDATED_THE_VIEWING_ALERT in capsys.readouterr().out
   assert stored_alerts( database_path ) == [
      StoredAlert( POLAR_BEAR, TUNDRA_TREK, SENTENCE, DATE_2026_12_13 ),
   ]


def Test_CheckSchedules_TestLaterEnd_ExpectExtendedAlert(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_home( database_path, POLAR_BEAR, TUNDRA_TREK )
   insert_closure(
      database_path,
      THE_POLAR_BEAR_UNDERWATER_VIEWING_AREA_IS_CLOSED,
      THE_POOL_IS_STILL_OPEN,
      DATE_2026_07_09,
      DATE_2026_12_14,
   )
   insert_alert( database_path, SENTENCE, DATE_2026_12_13 )
   monkeypatch.setattr( ViewingAlertSentenceBuilder, 'write', classmethod( written_sentence ) )
   CheckReport.reset_fixed_count()

   result = ClosureViewingAlertChecker.check_schedules( database_path, TODAY )

   output = capsys.readouterr().out
   assert result == 0
   assert f'Extended the viewing alert through { DateValues.display_date_string( date( 2026, 12, 14 ) ) }.' in output
   assert UPDATED_THE_VIEWING_ALERT not in output
   assert SENTENCE not in output
   assert stored_alerts( database_path ) == [
      StoredAlert( POLAR_BEAR, TUNDRA_TREK, SENTENCE, DATE_2026_12_14 ),
   ]


def Test_CheckSchedules_TestClosureEndsToday_ExpectAlertEndsToday(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_home( database_path, POLAR_BEAR, TUNDRA_TREK )
   insert_closure(
      database_path,
      THE_POLAR_BEAR_UNDERWATER_VIEWING_AREA_IS_CLOSED,
      THE_POOL_IS_STILL_OPEN,
      DATE_2026_07_09,
      DATE_2026_11_13,
   )
   monkeypatch.setattr( ViewingAlertSentenceBuilder, 'write', classmethod( written_sentence ) )
   CheckReport.reset_fixed_count()

   ClosureViewingAlertChecker.check_schedules( database_path, TODAY )

   assert stored_alerts( database_path ) == [
      StoredAlert( POLAR_BEAR, TUNDRA_TREK, SENTENCE, DATE_2026_11_13 ),
   ]


def Test_CheckSchedules_TestNoOutsideService_ExpectLocalSentence(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_home( database_path, POLAR_BEAR, TUNDRA_TREK )
   insert_closure(
      database_path,
      THE_POLAR_BEAR_UNDERWATER_VIEWING_AREA_IS_CLOSED,
      THE_POOL_IS_STILL_OPEN,
      DATE_2026_07_09,
      DATE_2026_12_13,
   )
   CheckReport.reset_fixed_count()

   result = ClosureViewingAlertChecker.check_schedules( database_path, TODAY )

   sentence = (
      'The polar bear underwater viewing area at Tundra Trek is closed. '
      'The pool is still open.'
   )
   assert result == 0
   assert sentence in capsys.readouterr().out
   assert stored_alerts( database_path ) == [
      StoredAlert( POLAR_BEAR, TUNDRA_TREK, sentence, DATE_2026_12_13 ),
   ]


def Test_CheckSchedules_TestSameAlert_ExpectNoRewrite(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_home( database_path, POLAR_BEAR, TUNDRA_TREK )
   insert_closure(
      database_path,
      THE_POLAR_BEAR_UNDERWATER_VIEWING_AREA_IS_CLOSED,
      THE_POOL_IS_STILL_OPEN,
      DATE_2026_07_09,
      DATE_2026_12_13,
   )
   insert_alert( database_path, SENTENCE, DATE_2026_12_13 )
   monkeypatch.setattr( ViewingAlertSentenceBuilder, 'write', classmethod( written_sentence ) )
   CheckReport.reset_fixed_count()

   result = ClosureViewingAlertChecker.check_schedules( database_path, TODAY )

   assert result == 0
   assert CheckReport.fixed_count == 0
   assert CheckReport.category_line( 'checks.animalAlerts', 0 ) in capsys.readouterr().out


def Test_CheckSchedules_TestDeparture_ExpectNoAlert(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_home( database_path, SNOW_LEOPARD, EURASIA_WILDS )
   insert_closure(
      database_path,
      PEMBA_THE_SNOW_LEOPARD_IS_MOVING_TO_A_NEW_ZOO,
      SHE_CAN_BE_SEEN_THROUGH_MAY_8,
      DATE_2026_05_02,
      DATE_2026_05_08,
      UpdateType.DEPARTURE.value,
   )
   calls: list[ bool ] = []

   def write(
         cls: type,
         species: str,
         exhibit: str,
         off_display: bool,
         scope: str,
         title: str,
         description: str,
         enclosures: list[ str ],
         closed: list[ str ] ) -> ViewingAlertSentence:
      calls.append( off_display )
      return ViewingAlertSentence( SENTENCE )

   monkeypatch.setattr( ViewingAlertSentenceBuilder, 'write', classmethod( write ) )
   CheckReport.reset_fixed_count()

   ClosureViewingAlertChecker.check_schedules( database_path, TODAY )

   assert calls == []
   assert stored_alerts( database_path ) == []


def Test_CheckSchedules_TestOffDisplay_ExpectOffDisplayFact(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_home( database_path, POLAR_BEAR, TUNDRA_TREK )
   insert_home( database_path, POLAR_BEAR, EURASIA_WILDS )
   insert_away( database_path, POLAR_BEAR, TUNDRA_TREK )
   insert_closure(
      database_path,
      THE_POLAR_BEAR_HABITAT_IS_CLOSED,
      '',
      DATE_2026_11_13,
      DATE_2026_12_13,
   )
   calls: list[ bool ] = []

   def write(
         cls: type,
         species: str,
         exhibit: str,
         off_display: bool,
         scope: str,
         title: str,
         description: str,
         enclosures: list[ str ],
         closed: list[ str ] ) -> ViewingAlertSentence:
      calls.append( off_display )
      return ViewingAlertSentence(
         THE_POLAR_BEAR_IS_TEMPORARILY_OFF_DISPLAY_AT_TUNDR,
      )

   monkeypatch.setattr( ViewingAlertSentenceBuilder, 'write', classmethod( write ) )
   CheckReport.reset_fixed_count()

   ClosureViewingAlertChecker.check_schedules( database_path, TODAY )

   assert calls == [ True ]
   assert stored_alerts( database_path ) == [
      StoredAlert(
         POLAR_BEAR,
         TUNDRA_TREK,
         THE_POLAR_BEAR_IS_TEMPORARILY_OFF_DISPLAY_AT_TUNDR,
         DATE_2026_12_13,
      ),
   ]


def Test_CheckSchedules_TestEndedAlertWithoutClosure_ExpectKept(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_viewing_alert(
      database_path,
      SNOW_LEOPARD,
      EURASIA_WILDS,
      PEMBA_IS_MOVING_TO_A_NEW_ZOO,
      DATE_2026_05_02,
      DATE_2026_05_08,
   )
   CheckReport.reset_fixed_count()

   result = ClosureViewingAlertChecker.check_schedules( database_path, TODAY )

   assert result == 0
   assert CheckReport.fixed_count == 0
   assert REMOVED_THE_VIEWING_ALERT not in capsys.readouterr().out
   assert stored_alerts( database_path ) == [
      StoredAlert( SNOW_LEOPARD, EURASIA_WILDS, PEMBA_IS_MOVING_TO_A_NEW_ZOO, DATE_2026_05_08 ),
   ]


def Test_CheckSchedules_TestActiveAlertWithoutClosure_ExpectRemoved(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   message = 'The polar bears may spend more time off display.'
   insert_viewing_alert(
      database_path,
      POLAR_BEAR,
      TUNDRA_TREK,
      message,
      DATE_2026_11_01,
      DATE_2026_12_13,
   )
   CheckReport.reset_fixed_count()

   result = ClosureViewingAlertChecker.check_schedules( database_path, TODAY )

   output = capsys.readouterr().out
   photo = AnimalDetailImage.source( TUNDRA_TREK, POLAR_BEAR )

   assert result == 0
   assert CheckReport.fixed_count == 1
   assert REMOVED_THE_VIEWING_ALERT in output
   assert message in output
   assert stored_alerts( database_path ) == []

   if ( Paths.ROOT / photo ).is_file():
      assert photo in output


def Test_CheckSchedules_TestClosureBesideUnrelatedAlert_ExpectUnrelatedRemoved(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_home( database_path, POLAR_BEAR, TUNDRA_TREK )
   insert_closure(
      database_path,
      THE_POLAR_BEAR_UNDERWATER_VIEWING_AREA_IS_CLOSED,
      THE_POOL_IS_STILL_OPEN,
      DATE_2026_07_09,
      DATE_2026_12_13,
   )
   insert_alert( database_path, SENTENCE, DATE_2026_12_13 )
   message = 'The snow leopards can be seen on Mondays.'
   insert_viewing_alert(
      database_path,
      SNOW_LEOPARD,
      EURASIA_WILDS,
      message,
      DATE_2026_11_01,
      DATE_2026_12_13,
   )
   monkeypatch.setattr( ViewingAlertSentenceBuilder, 'write', classmethod( written_sentence ) )
   CheckReport.reset_fixed_count()

   result = ClosureViewingAlertChecker.check_schedules( database_path, TODAY )

   output = capsys.readouterr().out

   assert result == 0
   assert CheckReport.fixed_count == 1
   assert REMOVED_THE_VIEWING_ALERT in output
   assert message in output
   assert stored_alerts( database_path ) == [
      StoredAlert( POLAR_BEAR, TUNDRA_TREK, SENTENCE, DATE_2026_12_13 ),
   ]


def Test_CheckSchedules_TestIndoorEnclosure_ExpectOnlyThatHabitat(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_home( database_path, SUMATRAN_ORANGUTAN, INDO_MALAYA_PAVILION )
   connection = sqlite3.connect( database_path )
   connection.execute(
      """   INSERT INTO EnclosureViewing ( SPECIES, EXHIBIT, NAME )
            VALUES ( 'Sumatran Orangutan', 'Indo-Malaya Pavilion', 'Indoor' )
      """
   )
   connection.execute(
      """   INSERT INTO EnclosureViewing ( SPECIES, EXHIBIT, NAME )
            VALUES ( 'Sumatran Orangutan', 'Indo-Malaya Pavilion', 'Outdoor' )
      """
   )
   connection.execute(
      f"""   INSERT INTO AnimalStatus (
               SPECIES, EXHIBIT, IS_OFF_DISPLAY, OFF_DISPLAY_FOR_SEASON,
               VIEWING_SCOPE, OFF_DISPLAY_START, OFF_DISPLAY_END,
               CLOSURE_UPDATE_TITLE, CLOSURE_UPDATE_START
            ) VALUES (
               'Sumatran Orangutan', 'Indo-Malaya Pavilion', 1, 0,
               'Indoor', '{ DateValues.date_key_string( date( 2026, 11, 1 ) ) }', '{ DateValues.date_key_string( date( 2026, 11, 30 ) ) }', NULL, NULL
            )
      """
   )
   connection.commit()
   connection.close()
   insert_closure(
      database_path,
      'Indo-Malaya Pavilion Construction',
      'The Sumatran orangutan indoor habitat and a portion of the '
      'Indo-Malaya Pavilion are closed due to construction.',
      DATE_2026_11_12,
      DATE_2026_12_13,
   )
   CheckReport.reset_fixed_count()

   result = ClosureViewingAlertChecker.check_schedules( database_path, TODAY )

   sentence = (
      'The Sumatran orangutan indoor habitat is closed due to construction. '
      'The Sumatran orangutans can be seen in the outdoor habitat.'
   )
   assert result == 0
   assert sentence in capsys.readouterr().out
   assert stored_alerts( database_path ) == [
      StoredAlert( SUMATRAN_ORANGUTAN, INDO_MALAYA_PAVILION, sentence, DATE_2026_12_13 ),
   ]


def Test_Choose_TestSeveralAnimals_ExpectSortedBySpeciesAndExhibit() -> None:
   alerts = ClosureViewingAlert.choose(
      [
         notice(
            THE_POLAR_BEAR_HABITAT_IS_CLOSED,
            '',
            DATE_2026_11_13,
            DATE_2026_12_13,
         ),
         notice(
            THE_POLAR_BEAR_HABITAT_IS_CLOSED.replace( POLAR_BEAR.lower(), RED_PANDA.lower() ),
            '',
            DATE_2026_11_13,
            DATE_2026_12_13,
         ),
      ],
      [
         home( POLAR_BEAR, TUNDRA_TREK ),
         home( RED_PANDA, EURASIA_WILDS ),
      ],
      [],
      [],
      TODAY,
   )

   assert [ alert.species for alert in alerts ] == sorted( [ POLAR_BEAR, RED_PANDA ], key=str.casefold )
