from __future__ import annotations

import ast
from collections.abc import Callable
from pathlib import Path
import re

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_docstring_constants import PythonDocstringConstants


class PythonUnitTestStringLiterals():
   @classmethod
   def string_literals( cls, tree: ast.AST ) -> list[ ast.Constant ]:
      skipped = PythonDocstringConstants.docstring_constant_ids( tree )
      literals: list[ ast.Constant ] = []

      for node in ast.walk( tree ):
         if (
               not isinstance( node, ast.Constant )
               or not isinstance( node.value, str )
               or id( node ) in skipped ):
            continue

         literals.append( node )

      return literals


   @classmethod
   def match_line( cls, node: ast.Constant, match: re.Match[ str ] ) -> int:
      return node.lineno + node.value.count( '\n', 0, match.start() )


   @classmethod
   def check_matches(
         cls,
         test_path: Path,
         tree: ast.AST,
         pattern: re.Pattern[ str ],
         oracles: frozenset[ str ],
         message_key: str,
         helper: str,
         is_reportable: Callable[ [ str ], bool ] | None = None ) -> list[ str ]:
      display_path = HouseStyleViolationReporter.get_display_path( test_path )

      if display_path in oracles:
         return []

      violations: list[ str ] = []

      for node in cls.string_literals( tree ):
         for match in pattern.finditer( node.value ):
            value = match.group( 0 )

            if is_reportable != None and not is_reportable( value ):
               continue

            violations.append( AppStringProvider.format(
               message_key,
               path=display_path,
               line=cls.match_line( node, match ),
               value=repr( value ),
               helper=helper ) )

      return violations
