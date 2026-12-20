from __future__ import annotations

from dataclasses import dataclass

from tools.lint.class_parents import ClassParents
from tools.lint.method_definition import MethodDefinition


@dataclass
class PythonUnusedMethodCandidates:
   class_parents: list[ ClassParents ]
   methods: list[ MethodDefinition ]
