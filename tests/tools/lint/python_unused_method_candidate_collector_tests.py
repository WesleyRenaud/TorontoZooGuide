from __future__ import annotations

import ast
from pathlib import Path

from tools.lint.class_parents import ClassParents
from tools.lint.method_definition import MethodDefinition
from tools.lint.python_unused_method_candidate_collector import PythonUnusedMethodCandidateCollector


def _class( source: str ) -> ast.ClassDef:
   for node in ast.walk( ast.parse( source ) ):
      if isinstance( node, ast.ClassDef ):
         return node

   raise AssertionError( source )


def _names( methods: list[ MethodDefinition ] ) -> list[ str ]:
   return [ f'{ method.class_name }.{ method.name }' for method in methods ]


def Test_ParentNames_TestNoBases_ExpectNoNames() -> None:
   assert PythonUnusedMethodCandidateCollector.parent_names( _class( 'class A():\n   pass\n' ) ) == []


def Test_ParentNames_TestNameBases_ExpectNames() -> None:
   assert PythonUnusedMethodCandidateCollector.parent_names( _class( 'class A( B, C ):\n   pass\n' ) ) == [ 'B', 'C' ]


def Test_ParentNames_TestAttributeAndSubscriptBases_ExpectAttributeNames() -> None:
   source = 'class A( pkg.B, C[ int ], pkg.D[ str ] ):\n   pass\n'

   assert PythonUnusedMethodCandidateCollector.parent_names( _class( source ) ) == [ 'B', 'C', 'D' ]


def Test_ParentNames_TestKeywordOnlyBase_ExpectNoNames() -> None:
   assert PythonUnusedMethodCandidateCollector.parent_names( _class( 'class A( metaclass=M ):\n   pass\n' ) ) == []


def Test_IsDispatchedDynamically_TestHttpHandlerMethod_ExpectDispatched() -> None:
   assert PythonUnusedMethodCandidateCollector.is_dispatched_dynamically( 'do_GET', [ 'BaseHTTPRequestHandler' ] ) == True


def Test_IsDispatchedDynamically_TestVisitorMethod_ExpectDispatched() -> None:
   assert PythonUnusedMethodCandidateCollector.is_dispatched_dynamically( 'visit_Name', [ 'NodeVisitor' ] ) == True


def Test_IsDispatchedDynamically_TestHandlerMethodOnOtherBase_ExpectNotDispatched() -> None:
   assert PythonUnusedMethodCandidateCollector.is_dispatched_dynamically( 'do_GET', [ 'NodeVisitor' ] ) == False


def Test_IsDispatchedDynamically_TestOrdinaryMethod_ExpectNotDispatched() -> None:
   assert PythonUnusedMethodCandidateCollector.is_dispatched_dynamically( 'helper', [ 'BaseHTTPRequestHandler' ] ) == False


def Test_IsDispatchedDynamically_TestNoBases_ExpectNotDispatched() -> None:
   assert PythonUnusedMethodCandidateCollector.is_dispatched_dynamically( 'visit_Name', [] ) == False


def Test_IsExemptMethod_TestDunderMethod_ExpectExempt() -> None:
   assert PythonUnusedMethodCandidateCollector.is_exempt_method( '__init__', [] ) == True


def Test_IsExemptMethod_TestDispatchedMethod_ExpectExempt() -> None:
   assert PythonUnusedMethodCandidateCollector.is_exempt_method( 'visit_Call', [ 'NodeVisitor' ] ) == True


def Test_IsExemptMethod_TestOrdinaryMethod_ExpectNotExempt() -> None:
   assert PythonUnusedMethodCandidateCollector.is_exempt_method( 'open', [] ) == False


def Test_ClassMethods_TestMixedBody_ExpectCandidateMethods() -> None:
   path = Path( 'api/zoo.py' )
   node = _class( 'class Zoo():\n   def __init__( self ) -> None:\n      pass\n\n   def open( self ) -> None:\n      pass\n\n   value = 1\n\n   async def close( self ) -> None:\n      pass\n' )

   assert PythonUnusedMethodCandidateCollector.class_methods( path, node, [] ) == [
      MethodDefinition( path, 5, 'Zoo', 'open' ),
      MethodDefinition( path, 10, 'Zoo', 'close' ),
   ]


def Test_ClassMethods_TestDispatchedMethods_ExpectSkipped() -> None:
   node = _class( 'class V( NodeVisitor ):\n   def visit_Name( self, node: ast.Name ) -> None:\n      pass\n\n   def helper( self ) -> None:\n      pass\n' )

   assert _names( PythonUnusedMethodCandidateCollector.class_methods( Path( 'api/v.py' ), node, [ 'NodeVisitor' ] ) ) == [ 'V.helper' ]


def Test_RecordClassParents_TestNewClass_ExpectAppended() -> None:
   class_parents = [ ClassParents( 'Zoo', [] ) ]

   PythonUnusedMethodCandidateCollector.record_class_parents( class_parents, ClassParents( 'Gate', [ 'Zoo' ] ) )

   assert class_parents == [ ClassParents( 'Zoo', [] ), ClassParents( 'Gate', [ 'Zoo' ] ) ]


def Test_RecordClassParents_TestRepeatedClassName_ExpectReplacedInPlace() -> None:
   class_parents = [ ClassParents( 'Dup', [ 'A' ] ), ClassParents( 'B', [] ) ]

   PythonUnusedMethodCandidateCollector.record_class_parents( class_parents, ClassParents( 'Dup', [ 'B' ] ) )

   assert class_parents == [ ClassParents( 'Dup', [ 'B' ] ), ClassParents( 'B', [] ) ]


def Test_CollectClass_TestClassNode_ExpectClassesAndMethodsUpdated() -> None:
   path = Path( 'api/zoo.py' )
   class_parents: list[ ClassParents ] = []
   methods: list[ MethodDefinition ] = []

   PythonUnusedMethodCandidateCollector.collect_class(
      path,
      _class( 'class Zoo( Base ):\n   def open( self ) -> None:\n      pass\n' ),
      class_parents,
      methods )

   assert class_parents == [ ClassParents( 'Zoo', [ 'Base' ] ) ]
   assert methods == [ MethodDefinition( path, 2, 'Zoo', 'open' ) ]


def Test_Collect_TestTrees_ExpectClassesAndCandidateMethods() -> None:
   zoo = Path( 'api/zoo.py' )
   gate = Path( 'api/gate.py' )
   trees = {
      zoo: ast.parse( 'class Zoo():\n   def open( self ) -> None:\n      pass\n\n   def __repr__( self ) -> str:\n      return ""\n\ndef helper() -> None:\n   pass\n' ),
      gate: ast.parse( 'class Gate( Zoo ):\n   class Inner():\n      def toggle( self ) -> None:\n         pass\n' ),
   }

   candidates = PythonUnusedMethodCandidateCollector.collect( trees )

   assert candidates.class_parents == [
      ClassParents( 'Zoo', [] ),
      ClassParents( 'Gate', [ 'Zoo' ] ),
      ClassParents( 'Inner', [] ),
   ]
   assert candidates.methods == [
      MethodDefinition( zoo, 2, 'Zoo', 'open' ),
      MethodDefinition( gate, 3, 'Inner', 'toggle' ),
   ]


def Test_Collect_TestRepeatedClassName_ExpectLastParentsInFirstPosition() -> None:
   first = Path( 'api/first.py' )
   second = Path( 'api/second.py' )
   trees = {
      first: ast.parse( 'class A():\n   pass\n\n\nclass Dup( A ):\n   pass\n' ),
      second: ast.parse( 'class B():\n   pass\n\n\nclass Dup( B ):\n   pass\n' ),
   }

   candidates = PythonUnusedMethodCandidateCollector.collect( trees )

   assert candidates.class_parents == [
      ClassParents( 'A', [] ),
      ClassParents( 'Dup', [ 'B' ] ),
      ClassParents( 'B', [] ),
   ]


def Test_Collect_TestNoTrees_ExpectNoCandidates() -> None:
   candidates = PythonUnusedMethodCandidateCollector.collect( {} )

   assert candidates.class_parents == []
   assert candidates.methods == []
