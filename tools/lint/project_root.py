from __future__ import annotations

from pathlib import Path


class ProjectRoot():
   @classmethod
   def find( cls ) -> Path:
      current = Path( __file__ ).resolve().parent

      while current != current.parent:
         if ( current / 'pyproject.toml' ).exists():
            return current

         current = current.parent

      return Path( __file__ ).resolve().parents[ 2 ]
