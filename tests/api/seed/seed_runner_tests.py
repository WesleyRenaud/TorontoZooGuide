from __future__ import annotations

from contextlib import closing
import runpy
import sqlite3

import pytest

from api.seed.schema_creator import SchemaCreator
from api.seed.seed_runner import SeedRunner

DATABASE_SCHEMA_AND_SEED_DATA_APPLIED_SUCCESSFULLY = 'Database schema and seed data applied successfully.'
TEST_GIFT_SHOP = 'Test Gift Shop'
TUNDRA_TACOS = 'Tundra Tacos'

class _Conn:
   calls: list[ str ]
   _cursor: sqlite3.Cursor


   def __init__( self, calls: list[ str ], cursor: sqlite3.Cursor ) -> None:
      self.calls = calls
      self._cursor = cursor


   def cursor( self ) -> sqlite3.Cursor:
      self.calls.append( 'cursor' )
      return self._cursor


   def commit( self ) -> None:
      self.calls.append( 'commit' )


   def close( self ) -> None:
      self.calls.append( 'close' )


def Test_CreateSchema_TestExistingClosureStatuses_ExpectPreserved() -> None:
   with closing( sqlite3.connect( ':memory:' ) ) as connection:
      cursor = connection.cursor()
      SchemaCreator.create( cursor )
      cursor.execute(
         'INSERT INTO RestaurantStatus ( RESTAURANT, IS_CLOSED, CLOSED_FOR_SEASON ) '
         'VALUES ( ?, 1, 1 )',
         ( TUNDRA_TACOS, ),
      )
      cursor.execute(
         'INSERT INTO GiftShopStatus ( GIFT_SHOP, IS_CLOSED, CLOSED_FOR_SEASON ) '
         'VALUES ( ?, 1, 1 )',
         ( TEST_GIFT_SHOP, ),
      )

      SchemaCreator.create( cursor )

      assert cursor.execute(
         'SELECT RESTAURANT, IS_CLOSED, CLOSED_FOR_SEASON FROM RestaurantStatus'
      ).fetchall() == [ ( TUNDRA_TACOS, 1, 1 ) ]
      assert cursor.execute(
         'SELECT GIFT_SHOP, IS_CLOSED, CLOSED_FOR_SEASON FROM GiftShopStatus'
      ).fetchall() == [ ( TEST_GIFT_SHOP, 1, 1 ) ]


def Test_ApplySchema_TestMonkeypatchedConnect_ExpectSchemaMigrateCommit(
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   calls: list[ str ] = []
   conn = sqlite3.connect( ':memory:' )
   cursor = conn.cursor()

   monkeypatch.setattr(
      'api.seed.seed_runner.sqlite3.connect',
      lambda db_path: _Conn( calls, cursor ) )
   monkeypatch.setattr(
      'api.seed.seed_runner.SchemaCreator.create',
      lambda cur: calls.append( 'schema' ) )
   monkeypatch.setattr(
      'api.seed.seed_runner.MigrationRunner.run_on_cursor',
      lambda cur, *, db_path, skip_before=None: calls.append( f'migrate:{ skip_before }' ) )

   SeedRunner.apply_schema( db_path=':memory:' )

   assert calls == [
      'cursor',
      'schema',
      'migrate:011_runtime_schema_column_additions.sql',
      'commit',
      'close',
   ]
   conn.close()


def Test_ApplySeedData_TestMonkeypatchedConnect_ExpectSeedCommit(
      monkeypatch: pytest.MonkeyPatch,
) -> None:
   calls: list[ str ] = []
   conn = sqlite3.connect( ':memory:' )
   cursor = conn.cursor()

   monkeypatch.setattr(
      'api.seed.seed_runner.sqlite3.connect',
      lambda db_path: _Conn( calls, cursor ) )
   monkeypatch.setattr(
      'api.seed.seed_runner.StaticDataSeeder.seed',
      lambda cur: calls.append( 'seed' ) )

   SeedRunner.apply_seed_data( db_path=':memory:' )

   assert calls == [ 'cursor', 'seed', 'commit', 'close' ]
   conn.close()


def Test_Main_TestMonkeypatchedConnect_ExpectSchemaMigrateSeedCommit(
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   calls: list[ str ] = []
   conn = sqlite3.connect( ':memory:' )
   cursor = conn.cursor()

   monkeypatch.setattr(
      'api.seed.seed_runner.sqlite3.connect',
      lambda db_path: _Conn( calls, cursor ) )
   monkeypatch.setattr(
      'api.seed.seed_runner.SchemaCreator.create',
      lambda cur: calls.append( 'schema' ) )
   monkeypatch.setattr(
      'api.seed.seed_runner.MigrationRunner.run_on_cursor',
      lambda cur, *, db_path, skip_before=None: calls.append( f'migrate:{ skip_before }' ) )
   monkeypatch.setattr(
      'api.seed.seed_runner.StaticDataSeeder.seed',
      lambda cur: calls.append( 'seed' ) )

   SeedRunner.main( db_path=':memory:' )

   assert calls == [
      'cursor',
      'schema',
      'migrate:011_runtime_schema_column_additions.sql',
      'seed',
      'commit',
      'close',
   ]
   assert DATABASE_SCHEMA_AND_SEED_DATA_APPLIED_SUCCESSFULLY in capsys.readouterr().out
   conn.close()


def Test_ModuleMain_TestMonkeypatchedConnect_ExpectSchemaMigrateSeedCommit(
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   calls: list[ str ] = []
   conn = sqlite3.connect( ':memory:' )
   cursor = conn.cursor()

   monkeypatch.setattr(
      'api.seed.seed_runner.sqlite3.connect',
      lambda db_path: _Conn( calls, cursor ) )
   monkeypatch.setattr(
      'api.seed.seed_runner.SchemaCreator.create',
      lambda cur: calls.append( 'schema' ) )
   monkeypatch.setattr(
      'api.seed.seed_runner.MigrationRunner.run_on_cursor',
      lambda cur, *, db_path, skip_before=None: calls.append( f'migrate:{ skip_before }' ) )
   monkeypatch.setattr(
      'api.seed.seed_runner.StaticDataSeeder.seed',
      lambda cur: calls.append( 'seed' ) )

   runpy.run_module( 'api.seed.seed_runner', run_name='__main__' )

   assert calls == [
      'cursor',
      'schema',
      'migrate:011_runtime_schema_column_additions.sql',
      'seed',
      'commit',
      'close',
   ]
   assert DATABASE_SCHEMA_AND_SEED_DATA_APPLIED_SUCCESSFULLY in capsys.readouterr().out
   conn.close()
