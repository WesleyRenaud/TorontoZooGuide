from __future__ import annotations

import sqlite3
from typing import NamedTuple

from api_test_support.sqlite_schema_support import column_names
from api_test_support.test_places import TestPlaces

from api.seed.migrations.migration_runner import MigrationRunner
from api.seed.schema_creator import SchemaCreator
from api.seed.static_data_seeder import StaticDataSeeder
from api.shared.enums.position import Position

AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
AFRICA_ZOOMOBILE_STATION = TestPlaces.transportation.AFRICA_ZOOMOBILE_STATION
CANADIAN_DOMAIN_ZOOMOBILE_STATION = TestPlaces.transportation.CANADIAN_DOMAIN_ZOOMOBILE_STATION
EURASIA_DRIVE_THRU = 'Eurasia Drive Thru'
EURASIA_WILDS = TestPlaces.exhibits.EURASIA_WILDS
EURASIA_ZOOMOBILE_STATION = TestPlaces.transportation.EURASIA_ZOOMOBILE_STATION
INDO_MALAYA_ZOOMOBILE_STATION = 'Indo-Malaya Zoomobile Station'
MAIN_ZOOMOBILE_STATION = TestPlaces.transportation.MAIN_ZOOMOBILE_STATION
TUNDRA_ZOOMOBILE_STATION = TestPlaces.transportation.TUNDRA_ZOOMOBILE_STATION

class RouteLeg( NamedTuple ):
   route: str
   from_station: str
   to_station: str


def marker_ids(
      prefix: str,
      start: int,
      end: int,
      maximum: int ) -> set[ str ]:
   marker_numbers = (
      range( start, end + 1 )
      if start <= end
      else [ *range( start, maximum + 1 ), *range( 1, end + 1 ) ]
   )

   return {
      f'{ prefix }-{ str( marker_number ).zfill( 3 ) }'
      for marker_number in marker_numbers
   }


EXPECTED_ZOOMOBILE_STATIONS = {
   MAIN_ZOOMOBILE_STATION,
   INDO_MALAYA_ZOOMOBILE_STATION,
   CANADIAN_DOMAIN_ZOOMOBILE_STATION,
   AFRICA_ZOOMOBILE_STATION,
   TUNDRA_ZOOMOBILE_STATION,
   EURASIA_ZOOMOBILE_STATION,
}

EXPECTED_ZOOMOBILE_ROUTES = {
   'summer',
   'winter',
}

EXPECTED_SUMMER_ROUTE_STATIONS = {
   MAIN_ZOOMOBILE_STATION,
   CANADIAN_DOMAIN_ZOOMOBILE_STATION,
   AFRICA_ZOOMOBILE_STATION,
   TUNDRA_ZOOMOBILE_STATION,
   EURASIA_ZOOMOBILE_STATION,
}

EXPECTED_WINTER_ROUTE_STATIONS = {
   MAIN_ZOOMOBILE_STATION,
   INDO_MALAYA_ZOOMOBILE_STATION,
   TUNDRA_ZOOMOBILE_STATION,
   EURASIA_ZOOMOBILE_STATION,
}

EXPECTED_ZOOMOBILE_LEGS = {
   ( MAIN_ZOOMOBILE_STATION, CANADIAN_DOMAIN_ZOOMOBILE_STATION, 20 ),
   ( CANADIAN_DOMAIN_ZOOMOBILE_STATION, AFRICA_ZOOMOBILE_STATION, 10 ),
   ( AFRICA_ZOOMOBILE_STATION, TUNDRA_ZOOMOBILE_STATION, 15 ),
   ( TUNDRA_ZOOMOBILE_STATION, EURASIA_ZOOMOBILE_STATION, 15 ),
   ( EURASIA_ZOOMOBILE_STATION, MAIN_ZOOMOBILE_STATION, 15 ),
   ( MAIN_ZOOMOBILE_STATION, INDO_MALAYA_ZOOMOBILE_STATION, 10 ),
   ( INDO_MALAYA_ZOOMOBILE_STATION, TUNDRA_ZOOMOBILE_STATION, 20 ),
}

EXPECTED_ZOOMOBILE_ROUTE_LEGS = {
   RouteLeg( 'summer', MAIN_ZOOMOBILE_STATION, CANADIAN_DOMAIN_ZOOMOBILE_STATION ),
   RouteLeg( 'summer', CANADIAN_DOMAIN_ZOOMOBILE_STATION, AFRICA_ZOOMOBILE_STATION ),
   RouteLeg( 'summer', AFRICA_ZOOMOBILE_STATION, TUNDRA_ZOOMOBILE_STATION ),
   RouteLeg( 'summer', TUNDRA_ZOOMOBILE_STATION, EURASIA_ZOOMOBILE_STATION ),
   RouteLeg( 'summer', EURASIA_ZOOMOBILE_STATION, MAIN_ZOOMOBILE_STATION ),
   RouteLeg( 'winter', MAIN_ZOOMOBILE_STATION, INDO_MALAYA_ZOOMOBILE_STATION ),
   RouteLeg( 'winter', INDO_MALAYA_ZOOMOBILE_STATION, TUNDRA_ZOOMOBILE_STATION ),
   RouteLeg( 'winter', TUNDRA_ZOOMOBILE_STATION, EURASIA_ZOOMOBILE_STATION ),
   RouteLeg( 'winter', EURASIA_ZOOMOBILE_STATION, MAIN_ZOOMOBILE_STATION ),
}

EXPECTED_ZOOMOBILE_TRANSPORTATION_ANIMALS = {
   (
      'Greater One-Horned Rhinoceros',
      TestPlaces.exhibits.INDO_MALAYA_OUTDOOR,
      TestPlaces.enclosures.OUTDOOR,
      MAIN_ZOOMOBILE_STATION,
      CANADIAN_DOMAIN_ZOOMOBILE_STATION,
   ),
   (
      TestPlaces.animals.SUMATRAN_ORANGUTAN,
      TestPlaces.exhibits.INDO_MALAYA_PAVILION,
      TestPlaces.enclosures.OUTDOOR,
      MAIN_ZOOMOBILE_STATION,
      CANADIAN_DOMAIN_ZOOMOBILE_STATION,
   ),
   (
      TestPlaces.animals.MASAI_GIRAFFE,
      AFRICA_SAVANNA,
      TestPlaces.enclosures.OUTDOOR,
      MAIN_ZOOMOBILE_STATION,
      CANADIAN_DOMAIN_ZOOMOBILE_STATION,
   ),
   (
      TestPlaces.animals.CHEETAH,
      AFRICA_SAVANNA,
      None,
      MAIN_ZOOMOBILE_STATION,
      CANADIAN_DOMAIN_ZOOMOBILE_STATION,
   ),
   (
      'Ostrich',
      AFRICA_SAVANNA,
      None,
      CANADIAN_DOMAIN_ZOOMOBILE_STATION,
      AFRICA_ZOOMOBILE_STATION,
   ),
   (
      TestPlaces.animals.GREVYS_ZEBRA,
      TestPlaces.exhibits.CANADIAN_DOMAIN,
      'Savanna Grasslands',
      CANADIAN_DOMAIN_ZOOMOBILE_STATION,
      AFRICA_ZOOMOBILE_STATION,
   ),
   (
      'Watusi Cattle',
      AFRICA_SAVANNA,
      None,
      AFRICA_ZOOMOBILE_STATION,
      TUNDRA_ZOOMOBILE_STATION,
   ),
   (
      'American Flamingo',
      TestPlaces.exhibits.AMERICAS_OUTDOOR_MAYAN_TEMPLE_RUINS,
      None,
      AFRICA_ZOOMOBILE_STATION,
      TUNDRA_ZOOMOBILE_STATION,
   ),
   (
      'Caribou',
      TestPlaces.exhibits.TUNDRA_TREK,
      None,
      AFRICA_ZOOMOBILE_STATION,
      TUNDRA_ZOOMOBILE_STATION,
   ),
   (
      'Asian Wild Horse',
      EURASIA_WILDS,
      EURASIA_DRIVE_THRU,
      TUNDRA_ZOOMOBILE_STATION,
      EURASIA_ZOOMOBILE_STATION,
   ),
   (
      'Domestic Yak',
      EURASIA_WILDS,
      EURASIA_DRIVE_THRU,
      TUNDRA_ZOOMOBILE_STATION,
      EURASIA_ZOOMOBILE_STATION,
   ),
   (
      'Highland Cattle',
      EURASIA_WILDS,
      None,
      TUNDRA_ZOOMOBILE_STATION,
      EURASIA_ZOOMOBILE_STATION,
   ),
}

EXPECTED_ROUTE_LEG_MARKERS = {
   RouteLeg( 'summer', MAIN_ZOOMOBILE_STATION, CANADIAN_DOMAIN_ZOOMOBILE_STATION ):
      marker_ids( 'zm-s', 5, 85, 297 ),
   RouteLeg( 'summer', CANADIAN_DOMAIN_ZOOMOBILE_STATION, AFRICA_ZOOMOBILE_STATION ):
      marker_ids( 'zm-s', 86, 127, 297 ),
   RouteLeg( 'summer', AFRICA_ZOOMOBILE_STATION, TUNDRA_ZOOMOBILE_STATION ):
      marker_ids( 'zm-s', 128, 184, 297 ),
   RouteLeg( 'summer', TUNDRA_ZOOMOBILE_STATION, EURASIA_ZOOMOBILE_STATION ):
      marker_ids( 'zm-s', 185, 251, 297 ),
   RouteLeg( 'summer', EURASIA_ZOOMOBILE_STATION, MAIN_ZOOMOBILE_STATION ):
      marker_ids( 'zm-s', 252, 4, 297 ),
   RouteLeg( 'winter', MAIN_ZOOMOBILE_STATION, INDO_MALAYA_ZOOMOBILE_STATION ):
      marker_ids( 'zm-w', 6, 31, 241 ),
   RouteLeg( 'winter', INDO_MALAYA_ZOOMOBILE_STATION, TUNDRA_ZOOMOBILE_STATION ):
      marker_ids( 'zm-w', 32, 112, 241 ),
   RouteLeg( 'winter', TUNDRA_ZOOMOBILE_STATION, EURASIA_ZOOMOBILE_STATION ):
      marker_ids( 'zm-w', 113, 209, 241 ),
   RouteLeg( 'winter', EURASIA_ZOOMOBILE_STATION, MAIN_ZOOMOBILE_STATION ):
      marker_ids( 'zm-w', 210, 5, 241 ),
}


def Test_Seed_TestZoomobileTransportationGraph_ExpectSchemaAndSeedIntegrity() -> None:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   cursor = conn.cursor()

   SchemaCreator.create( cursor )
   MigrationRunner.run_on_cursor(
      cursor,
      db_path=':memory:',
      skip_before='011_runtime_schema_column_additions.sql' )

   StaticDataSeeder.seed( cursor )
   conn.commit()

   assert 'IS_ALSO_ATTRACTION' in column_names( cursor, 'Transportation' )
   assert column_names( cursor, 'TransportationStation' ) >= {
      'TRANSPORTATION',
      'NAME',
      'DESCRIPTION',
      'X_COORD',
      'Y_COORD',
      'IS_MAIN_STATION',
   }
   assert 'ON_WINTER_ROUTE' not in column_names( cursor, 'TransportationStation' )
   assert column_names( cursor, 'TransportationRoute' ) >= {
      'TRANSPORTATION',
      'ROUTE',
   }
   assert column_names( cursor, 'TransportationRouteStation' ) >= {
      'TRANSPORTATION',
      'ROUTE',
      'STATION',
   }
   assert column_names( cursor, 'TransportationLeg' ) >= {
      'TRANSPORTATION',
      'FROM_STATION',
      'TO_STATION',
      'DURATION_MINUTES',
   }
   assert column_names( cursor, 'TransportationAnimal' ) >= {
      'TRANSPORTATION',
      'FROM_STATION',
      'TO_STATION',
      'SPECIES',
      'EXHIBIT',
      'ENCLOSURE_NAME',
   }
   assert column_names( cursor, 'TransportationRouteLeg' ) >= {
      'TRANSPORTATION',
      'ROUTE',
      'FROM_STATION',
      'TO_STATION',
   }
   assert column_names( cursor, 'TransportationRouteLegMarker' ) >= {
      'TRANSPORTATION',
      'ROUTE',
      'FROM_STATION',
      'TO_STATION',
      'MARKER_ID',
   }
   assert column_names( cursor, 'TransportationStationStatus' ) >= {
      'TRANSPORTATION',
      'STATION',
   }
   table_names = {
      row[ Position.FIRST ]
      for row in cursor.execute(
         "SELECT name FROM sqlite_master WHERE type = 'table';"
      ).fetchall()
   }
   assert 'ZoomobileStation' not in table_names
   assert 'ZoomobileStationStatus' not in table_names
   assert 'ZoomobileDayRoute' not in table_names
   assert 'ZoomobileRouteSchedule' not in table_names

   zoomobile = cursor.execute(
      """   SELECT NAME, IS_ALSO_ATTRACTION
            FROM Transportation
            WHERE NAME = 'Zoomobile';
      """
   ).fetchone()
   assert zoomobile is not None
   assert zoomobile[ 'IS_ALSO_ATTRACTION' ] == 1

   stations = {
      row[ 'NAME' ]
      for row in cursor.execute(
         """   SELECT NAME
               FROM TransportationStation
               WHERE TRANSPORTATION = 'Zoomobile';
         """
      ).fetchall()
   }
   assert stations == EXPECTED_ZOOMOBILE_STATIONS

   main_stations = {
      row[ 'NAME' ]
      for row in cursor.execute(
         """   SELECT NAME
               FROM TransportationStation
               WHERE TRANSPORTATION = 'Zoomobile'
               AND IS_MAIN_STATION = 1;
         """
      ).fetchall()
   }
   assert main_stations == { MAIN_ZOOMOBILE_STATION }

   routes = {
      row[ 'ROUTE' ]
      for row in cursor.execute(
         """   SELECT ROUTE
               FROM TransportationRoute
               WHERE TRANSPORTATION = 'Zoomobile';
         """
      ).fetchall()
   }
   assert routes == EXPECTED_ZOOMOBILE_ROUTES

   summer_stations = {
      row[ 'STATION' ]
      for row in cursor.execute(
         """   SELECT STATION
               FROM TransportationRouteStation
               WHERE TRANSPORTATION = 'Zoomobile'
               AND ROUTE = 'summer';
         """
      ).fetchall()
   }
   assert summer_stations == EXPECTED_SUMMER_ROUTE_STATIONS

   winter_stations = {
      row[ 'STATION' ]
      for row in cursor.execute(
         """   SELECT STATION
               FROM TransportationRouteStation
               WHERE TRANSPORTATION = 'Zoomobile'
               AND ROUTE = 'winter';
         """
      ).fetchall()
   }
   assert winter_stations == EXPECTED_WINTER_ROUTE_STATIONS

   indo_malaya = cursor.execute(
      """   SELECT DESCRIPTION, X_COORD, Y_COORD
            FROM TransportationStation
            WHERE TRANSPORTATION = 'Zoomobile'
            AND NAME = 'Indo-Malaya Zoomobile Station';
      """
   ).fetchone()
   assert indo_malaya[ 'DESCRIPTION' ] is not None
   assert 'Indo-Malaya station' in indo_malaya[ 'DESCRIPTION' ]
   assert indo_malaya[ 'X_COORD' ] == 51.847
   assert indo_malaya[ 'Y_COORD' ] == 83.383

   mapped_stations = {
      row[ 'NAME' ]
      for row in cursor.execute(
         """   SELECT NAME
               FROM TransportationStation
               WHERE TRANSPORTATION = 'Zoomobile'
               AND X_COORD IS NOT NULL
               AND Y_COORD IS NOT NULL;
         """
      ).fetchall()
   }
   assert mapped_stations == EXPECTED_ZOOMOBILE_STATIONS

   legs = {
      ( row[ 'FROM_STATION' ], row[ 'TO_STATION' ], row[ 'DURATION_MINUTES' ] )
      for row in cursor.execute(
         """   SELECT FROM_STATION, TO_STATION, DURATION_MINUTES
               FROM TransportationLeg
               WHERE TRANSPORTATION = 'Zoomobile';
         """
      ).fetchall()
   }
   assert legs == EXPECTED_ZOOMOBILE_LEGS

   transportation_animals = {
      (
         row[ 'SPECIES' ],
         row[ 'EXHIBIT' ],
         row[ 'ENCLOSURE_NAME' ],
         row[ 'FROM_STATION' ],
         row[ 'TO_STATION' ],
      )
      for row in cursor.execute(
         """   SELECT SPECIES, EXHIBIT, ENCLOSURE_NAME, FROM_STATION, TO_STATION
               FROM TransportationAnimal
               WHERE TRANSPORTATION = 'Zoomobile';
         """
      ).fetchall()
   }
   assert transportation_animals == EXPECTED_ZOOMOBILE_TRANSPORTATION_ANIMALS
   viewing_spots = {
      (
         row[ Position.FIRST ],
         row[ Position.SECOND ],
         row[ Position.THIRD ],
      )
      for row in transportation_animals
   }
   assert len( viewing_spots ) == len( transportation_animals )

   route_legs = {
      ( row[ 'ROUTE' ], row[ 'FROM_STATION' ], row[ 'TO_STATION' ] )
      for row in cursor.execute(
         """   SELECT ROUTE, FROM_STATION, TO_STATION
               FROM TransportationRouteLeg
               WHERE TRANSPORTATION = 'Zoomobile';
         """
      ).fetchall()
   }
   assert route_legs == EXPECTED_ZOOMOBILE_ROUTE_LEGS

   route_leg_markers: dict[ RouteLeg, set[ str ] ] = {}

   for row in cursor.execute(
         """   SELECT ROUTE, FROM_STATION, TO_STATION, MARKER_ID
               FROM TransportationRouteLegMarker
               WHERE TRANSPORTATION = 'Zoomobile';
         """
      ).fetchall():
      leg = RouteLeg( row[ 'ROUTE' ], row[ 'FROM_STATION' ], row[ 'TO_STATION' ] )

      if leg not in route_leg_markers:
         route_leg_markers[ leg ] = set()

      route_leg_markers[ leg ].add( row[ 'MARKER_ID' ] )

   assert route_leg_markers == EXPECTED_ROUTE_LEG_MARKERS
   assert sum( len( markers ) for markers in route_leg_markers.values() ) == 538

   conn.close()
