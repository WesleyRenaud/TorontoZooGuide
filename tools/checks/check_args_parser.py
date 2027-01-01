from __future__ import annotations

import argparse
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .paths import Paths


class CheckArgsParser():
   @classmethod
   def parse( cls, description: str ) -> argparse.Namespace:
      parser = argparse.ArgumentParser( description=description )
      parser.add_argument(
         '--database',
         type=Path,
         default=Paths.DATABASE,
         help=AppStringProvider.format( 'checks.databaseHelp' ),
      )
      return parser.parse_args()
