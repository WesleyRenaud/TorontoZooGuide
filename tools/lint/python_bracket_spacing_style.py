from __future__ import annotations

from io import BytesIO
from pathlib import Path
import tokenize

from tools.lint.house_style_violation import HouseStyleViolation
from tools.lint.python_bracket_token_spacing_style import PythonBracketTokenSpacingStyle
from tools.lint.python_f_string_bracket_spacing_style import PythonFStringBracketSpacingStyle


class PythonBracketSpacingStyle():
   @classmethod
   def check_file(
         cls,
         path: Path,
         file_text: str ) -> list[ HouseStyleViolation ]:
      tokens = [
         token
         for token in tokenize.tokenize( BytesIO( file_text.encode() ).readline )
         if token.type != tokenize.ENDMARKER
      ]
      violations: list[ HouseStyleViolation ] = []

      for index, token in enumerate( tokens ):
         if token.type == tokenize.STRING:
            violations.extend( PythonFStringBracketSpacingStyle.check_f_string_token( path, token ) )
            continue

         if token.type != tokenize.OP:
            continue

         PythonBracketTokenSpacingStyle.check_operator_token( violations, path, tokens, index )

      return violations
