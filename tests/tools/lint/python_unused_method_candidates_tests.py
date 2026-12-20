from __future__ import annotations

from pathlib import Path

from tools.lint.class_parents import ClassParents
from tools.lint.method_definition import MethodDefinition
from tools.lint.python_unused_method_candidates import PythonUnusedMethodCandidates


def Test_PythonUnusedMethodCandidates_TestClassParentsAndMethods_ExpectStoredValues() -> None:
   method = MethodDefinition( Path( 'api/zoo.py' ), 2, 'Zoo', 'open' )
   class_parents = [ ClassParents( 'Zoo', [ 'Base' ] ) ]
   candidates = PythonUnusedMethodCandidates( class_parents, [ method ] )

   assert candidates.class_parents == class_parents
   assert candidates.methods == [ method ]
