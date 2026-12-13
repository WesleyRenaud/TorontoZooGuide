from __future__ import annotations

import ast
from typing import NamedTuple


class FixtureLiteralPlan( NamedTuple ):
   name: str
   keeper: ast.Assign | ast.AnnAssign | None
   node: ast.Constant | None
