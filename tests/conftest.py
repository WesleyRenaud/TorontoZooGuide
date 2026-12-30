from __future__ import annotations

import os
from pathlib import Path
import sys

from api.app_string_provider import AppStringProvider


ROOT = Path( __file__ ).resolve().parents[ 1 ]
REAL_DATABASE_PATHS = { ROOT / 'animals.db', ROOT / 'itinerary.db' }


def forbid_real_database( event: str, args: tuple ) -> None:
   if event not in ( 'sqlite3.connect', 'open' ):
      return

   database = args[ 0 ]

   if isinstance( database, int ):
      return

   path = Path( os.fsdecode( database ) ).resolve()

   if path in REAL_DATABASE_PATHS:
      raise RuntimeError(
         AppStringProvider.format( 'lint.messages.realDatabaseInTests', path=path ) )


sys.addaudithook( forbid_real_database )
