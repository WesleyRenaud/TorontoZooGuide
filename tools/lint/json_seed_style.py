from __future__ import annotations

import re

from api.app_string_provider import AppStringProvider
from tools.lint.project_root import ProjectRoot


class JsonSeedStyle():
   ROOT = ProjectRoot.find()
   SEED_DATA_DIR = ROOT / 'api' / 'seed' / 'data'
   ESCAPE_PATTERN = re.compile( AppStringProvider.values()[ 'lint.jsonUnicodeEscape' ] )


   @classmethod
   def find_ascii_escapes( cls ) -> list[ str ]:
      violations: list[ str ] = []

      for path in sorted( cls.SEED_DATA_DIR.rglob( '*.json' ) ):
         for line_number, line in enumerate( path.read_text( encoding='utf-8' ).splitlines(), start=1 ):
            if cls.ESCAPE_PATTERN.search( line ):
               relative = path.relative_to( cls.ROOT )
               violations.append( AppStringProvider.format(
                  'lint.messages.pathAndLine',
                  path=relative,
                  line=line_number ) )

      return violations


   @classmethod
   def main( cls ) -> int:
      violations = cls.find_ascii_escapes()

      if not violations:
         return 0

      print( AppStringProvider.format( 'lint.messages.seedUnicodeHeader' ) )

      for violation in violations:
         print( violation )

      print( AppStringProvider.format( 'lint.messages.seedUnicodeFix' ) )
      return 1


if __name__ == '__main__':
   raise SystemExit( JsonSeedStyle.main() )
