from __future__ import annotations

from pathlib import Path
import sqlite3

import pytest

from api.request_connection_provider import RequestConnectionProvider


PRAGMA_DATABASE_LIST = 'PRAGMA database_list;'


def Test_Connect_TestRequestBlock_ExpectClearedAfterUse( tmp_path: Path ) -> None:
   animals_path = tmp_path / 'animals.db'
   sqlite3.connect( animals_path ).close()

   with RequestConnectionProvider.connect( animals_path ) as connection:
      assert RequestConnectionProvider.get() is connection

   assert RequestConnectionProvider.get() == None

   with pytest.raises( sqlite3.ProgrammingError ):
      connection.execute( PRAGMA_DATABASE_LIST )


def Test_Connect_TestRaisedError_ExpectCleared( tmp_path: Path ) -> None:
   animals_path = tmp_path / 'animals.db'
   sqlite3.connect( animals_path ).close()

   with pytest.raises( RuntimeError ):
      with RequestConnectionProvider.connect( animals_path ) as connection:
         raise RuntimeError( 'cleared' )

   assert RequestConnectionProvider.get() == None

   with pytest.raises( sqlite3.ProgrammingError ):
      connection.execute( PRAGMA_DATABASE_LIST )
