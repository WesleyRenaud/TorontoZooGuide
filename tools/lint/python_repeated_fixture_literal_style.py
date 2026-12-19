from __future__ import annotations

import ast
from pathlib import Path

from api.app_string_provider import AppStringProvider
from tools.lint.house_style_violation_reporter import HouseStyleViolationReporter
from tools.lint.python_fixture_literal_collector import PythonFixtureLiteralCollector
from tools.lint.python_repeated_fixture_literal_fixer import PythonRepeatedFixtureLiteralFixer
from tools.lint.python_repeated_fixture_plan import PythonRepeatedFixturePlan


class PythonRepeatedFixtureLiteralStyle():
   @classmethod
   def check_repeated_fixture_literals( cls, test_path: Path, tree: ast.AST ) -> list[ str ]:
      display_path = HouseStyleViolationReporter.get_display_path( test_path )
      grouped = PythonFixtureLiteralCollector.group_fixture_literals( tree )
      plan = PythonRepeatedFixturePlan.repeated_fixture_plan( tree )
      violations: list[ str ] = []

      for value, nodes in grouped.items():
         if value not in plan:
            continue

         _name, keeper, keeper_node = plan[ value ]

         for node in nodes:
            if (
                  keeper_node is not None
                  and node is keeper_node
                  and keeper is not None
                  and not PythonRepeatedFixturePlan.keeper_must_move( keeper, nodes, tree ) ):
               continue

            violations.append( AppStringProvider.format(
               'lint.messages.repeatedFixtureLiteral',
               path=display_path,
               line=node.lineno,
               value=repr( node.value ) ) )

      return violations


   @classmethod
   def fix_repeated_fixture_literals( cls, test_path: Path ) -> None:
      PythonRepeatedFixtureLiteralFixer.fix_repeated_fixture_literals( test_path )
