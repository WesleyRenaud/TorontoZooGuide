from __future__ import annotations

import sqlite3
from typing import NamedTuple

from api_test_support.sqlite_schema_support import column_names

from api.seed.migrations.migration_runner import MigrationRunner
from api.seed.schema_creator import SchemaCreator
from api.seed.static_data_seeder import StaticDataSeeder
from api.shared.enums.position import Position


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
   'Main Zoomobile Station',
   'Indo-Malaya Zoomobile Station',
   'Canadian Domain Zoomobile Station',
   'Africa Zoomobile Station',
   'Tundra Zoomobile Station',
   'Eurasia Zoomobile Station',
}

EXPECTED_ZOOMOBILE_ROUTES = {
   'summer',
   'winter',
}

EXPECTED_SUMMER_ROUTE_STATIONS = {
   'Main Zoomobile Station',
   'Canadian Domain Zoomobile Station',
   'Africa Zoomobile Station',
   'Tundra Zoomobile Station',
   'Eurasia Zoomobile Station',
}

EXPECTED_WINTER_ROUTE_STATIONS = {
   'Main Zoomobile Station',
   'Indo-Malaya Zoomobile Station',
   'Tundra Zoomobile Station',
   'Eurasia Zoomobile Station',
}

EXPECTED_ZOOMOBILE_LEGS = {
   ( 'Main Zoomobile Station', 'Canadian Domain Zoomobile Station', 20 ),
   ( 'Canadian Domain Zoomobile Station', 'Africa Zoomobile Station', 10 ),
   ( 'Africa Zoomobile Station', 'Tundra Zoomobile Station', 15 ),
   ( 'Tundra Zoomobile Station', 'Eurasia Zoomobile Station', 15 ),
   ( 'Eurasia Zoomobile Station', 'Main Zoomobile Station', 15 ),
   ( 'Main Zoomobile Station', 'Indo-Malaya Zoomobile Station', 10 ),
   ( 'Indo-Malaya Zoomobile Station', 'Tundra Zoomobile Station', 20 ),
}

EXPECTED_ZOOMOBILE_ROUTE_LEGS = {
   RouteLeg( 'summer', 'Main Zoomobile Station', 'Canadian Domain Zoomobile Station' ),
   RouteLeg( 'summer', 'Canadian Domain Zoomobile Station', 'Africa Zoomobile Station' ),
   RouteLeg( 'summer', 'Africa Zoomobile Station', 'Tundra Zoomobile Station' ),
   RouteLeg( 'summer', 'Tundra Zoomobile Station', 'Eurasia Zoomobile Station' ),
   RouteLeg( 'summer', 'Eurasia Zoomobile Station', 'Main Zoomobile Station' ),
   RouteLeg( 'winter', 'Main Zoomobile Station', 'Indo-Malaya Zoomobile Station' ),
   RouteLeg( 'winter', 'Indo-Malaya Zoomobile Station', 'Tundra Zoomobile Station' ),
   RouteLeg( 'winter', 'Tundra Zoomobile Station', 'Eurasia Zoomobile Station' ),
   RouteLeg( 'winter', 'Eurasia Zoomobile Station', 'Main Zoomobile Station' ),
}

EXPECTED_ZOOMOBILE_TRANSPORTATION_ANIMALS = {
   (
      'Greater One-Horned Rhinoceros',
      'Indo-Malaya Outdoor',
      'Outdoor',
      'Main Zoomobile Station',
      'Canadian Domain Zoomobile Station',
   ),
   (
      'Sumatran Orangutan',
      'Indo-Malaya Pavilion',
      'Outdoor',
      'Main Zoomobile Station',
      'Canadian Domain Zoomobile Station',
   ),
   (
      'Masai Giraffe',
      'Africa Savanna',
      'Outdoor',
      'Main Zoomobile Station',
      'Canadian Domain Zoomobile Station',
   ),
   (
      'Cheetah',
      'Africa Savanna',
      None,
      'Main Zoomobile Station',
      'Canadian Domain Zoomobile Station',
   ),
   (
      'Ostrich',
      'Africa Savanna',
      None,
      'Canadian Domain Zoomobile Station',
      'Africa Zoomobile Station',
   ),
   (
      "Grevy's Zebra",
      'Canadian Domain',
      'Savanna Grasslands',
      'Canadian Domain Zoomobile Station',
      'Africa Zoomobile Station',
   ),
   (
      'Watusi Cattle',
      'Africa Savanna',
      None,
      'Africa Zoomobile Station',
      'Tundra Zoomobile Station',
   ),
   (
      'American Flamingo',
      'Americas Outdoor Mayan Temple Ruins',
      None,
      'Africa Zoomobile Station',
      'Tundra Zoomobile Station',
   ),
   (
      'Caribou',
      'Tundra Trek',
      None,
      'Africa Zoomobile Station',
      'Tundra Zoomobile Station',
   ),
   (
      'Asian Wild Horse',
      'Eurasia Wilds',
      'Eurasia Drive Thru',
      'Tundra Zoomobile Station',
      'Eurasia Zoomobile Station',
   ),
   (
      'Domestic Yak',
      'Eurasia Wilds',
      'Eurasia Drive Thru',
      'Tundra Zoomobile Station',
      'Eurasia Zoomobile Station',
   ),
   (
      'Highland Cattle',
      'Eurasia Wilds',
      None,
      'Tundra Zoomobile Station',
      'Eurasia Zoomobile Station',
   ),
}

EXPECTED_ROUTE_LEG_MARKERS = {
   RouteLeg( 'summer', 'Main Zoomobile Station', 'Canadian Domain Zoomobile Station' ):
      marker_ids( 'zm-s', 5, 85, 297 ),
   RouteLeg( 'summer', 'Canadian Domain Zoomobile Station', 'Africa Zoomobile Station' ):
      marker_ids( 'zm-s', 86, 127, 297 ),
   RouteLeg( 'summer', 'Africa Zoomobile Station', 'Tundra Zoomobile Station' ):
      marker_ids( 'zm-s', 128, 184, 297 ),
   RouteLeg( 'summer', 'Tundra Zoomobile Station', 'Eurasia Zoomobile Station' ):
      marker_ids( 'zm-s', 185, 251, 297 ),
   RouteLeg( 'summer', 'Eurasia Zoomobile Station', 'Main Zoomobile Station' ):
      marker_ids( 'zm-s', 252, 4, 297 ),
   RouteLeg( 'winter', 'Main Zoomobile Station', 'Indo-Malaya Zoomobile Station' ):
      marker_ids( 'zm-w', 6, 31, 241 ),
   RouteLeg( 'winter', 'Indo-Malaya Zoomobile Station', 'Tundra Zoomobile Station' ):
      marker_ids( 'zm-w', 32, 112, 241 ),
   RouteLeg( 'winter', 'Tundra Zoomobile Station', 'Eurasia Zoomobile Station' ):
      marker_ids( 'zm-w', 113, 209, 241 ),
   RouteLeg( 'winter', 'Eurasia Zoomobile Station', 'Main Zoomobile Station' ):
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
   assert main_stations == { 'Main Zoomobile Station' }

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
