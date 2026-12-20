from __future__ import annotations

from pathlib import Path

from tools.lint.class_family import ClassFamily
from tools.lint.class_neighbours import ClassNeighbours
from tools.lint.class_parents import ClassParents
from tools.lint.method_definition import MethodDefinition
from tools.lint.method_references import MethodReferences
from tools.lint.python_unused_method_usage import PythonUnusedMethodUsage


def _method( class_name: str, name: str ) -> MethodDefinition:
   return MethodDefinition( Path( 'api/zoo.py' ), 1, class_name, name )


def Test_ClassNeighbours_TestInheritance_ExpectLinkedNeighbours() -> None:
   class_parents = [
      ClassParents( 'Leaf', [ 'Base' ] ),
      ClassParents( 'Base', [] ),
      ClassParents( 'Other', [ 'Missing' ] ),
   ]

   assert PythonUnusedMethodUsage.class_neighbours( class_parents ) == [
      ClassNeighbours( 'Leaf', { 'Base' } ),
      ClassNeighbours( 'Base', { 'Leaf' } ),
      ClassNeighbours( 'Other', set() ),
   ]


def Test_ClassNeighbours_TestNoClasses_ExpectNoNeighbours() -> None:
   assert PythonUnusedMethodUsage.class_neighbours( [] ) == []


def Test_NeighboursOf_TestKnownClass_ExpectNeighbourNames() -> None:
   neighbours = [ ClassNeighbours( 'Leaf', { 'Base' } ), ClassNeighbours( 'Base', { 'Leaf' } ) ]

   assert PythonUnusedMethodUsage.neighbours_of( 'Leaf', neighbours ) == { 'Base' }


def Test_NeighboursOf_TestUnknownClass_ExpectNoNeighbours() -> None:
   assert PythonUnusedMethodUsage.neighbours_of( 'Missing', [ ClassNeighbours( 'Leaf', { 'Base' } ) ] ) == set()


def Test_ConnectedClasses_TestChain_ExpectWholeChain() -> None:
   neighbours = [
      ClassNeighbours( 'Leaf', { 'Mid' } ),
      ClassNeighbours( 'Mid', { 'Leaf', 'Base' } ),
      ClassNeighbours( 'Base', { 'Mid' } ),
      ClassNeighbours( 'Other', set() ),
   ]

   assert PythonUnusedMethodUsage.connected_classes( 'Leaf', neighbours ) == { 'Leaf', 'Mid', 'Base' }


def Test_ConnectedClasses_TestCycle_ExpectFamilyOnce() -> None:
   assert PythonUnusedMethodUsage.connected_classes( 'A', [
      ClassNeighbours( 'A', { 'B' } ),
      ClassNeighbours( 'B', { 'A' } ),
   ] ) == { 'A', 'B' }


def Test_ClassFamilies_TestInheritance_ExpectFamilies() -> None:
   class_parents = [
      ClassParents( 'Leaf', [ 'Mid' ] ),
      ClassParents( 'Mid', [ 'Base' ] ),
      ClassParents( 'Base', [] ),
      ClassParents( 'Other', [] ),
   ]

   assert PythonUnusedMethodUsage.class_families( class_parents ) == [
      ClassFamily( 'Leaf', { 'Leaf', 'Mid', 'Base' } ),
      ClassFamily( 'Mid', { 'Leaf', 'Mid', 'Base' } ),
      ClassFamily( 'Base', { 'Leaf', 'Mid', 'Base' } ),
      ClassFamily( 'Other', { 'Other' } ),
   ]


def Test_ClassFamilies_TestNoClasses_ExpectNoFamilies() -> None:
   assert PythonUnusedMethodUsage.class_families( [] ) == []


def Test_FamilyMembers_TestKnownClass_ExpectMemberNames() -> None:
   families = [ ClassFamily( 'Zoo', { 'Zoo', 'Base' } ), ClassFamily( 'Base', { 'Zoo', 'Base' } ) ]

   assert PythonUnusedMethodUsage.family_members( 'Zoo', families ) == { 'Zoo', 'Base' }


def Test_FamilyMembers_TestUnknownClass_ExpectNoMembers() -> None:
   assert PythonUnusedMethodUsage.family_members( 'Missing', [ ClassFamily( 'Zoo', { 'Zoo' } ) ] ) == set()


def Test_IsMethodUsed_TestUnqualifiedReference_ExpectUsed() -> None:
   references = MethodReferences()
   references.unqualified.add( 'open' )

   assert PythonUnusedMethodUsage.is_method_used( _method( 'Zoo', 'open' ), references, [ ClassFamily( 'Zoo', { 'Zoo' } ) ] ) == True


def Test_IsMethodUsed_TestQualifiedReferenceOnOwnClass_ExpectUsed() -> None:
   references = MethodReferences()
   references.qualified[ 'Zoo' ] = { 'open' }

   assert PythonUnusedMethodUsage.is_method_used( _method( 'Zoo', 'open' ), references, [ ClassFamily( 'Zoo', { 'Zoo' } ) ] ) == True


def Test_IsMethodUsed_TestQualifiedReferenceOnFamilyClass_ExpectUsed() -> None:
   references = MethodReferences()
   references.qualified[ 'Base' ] = { 'open' }

   assert PythonUnusedMethodUsage.is_method_used(
      _method( 'Zoo', 'open' ),
      references,
      [
         ClassFamily( 'Zoo', { 'Zoo', 'Base' } ),
         ClassFamily( 'Base', { 'Zoo', 'Base' } ),
      ] ) == True


def Test_IsMethodUsed_TestQualifiedReferenceOnUnrelatedClass_ExpectUnused() -> None:
   references = MethodReferences()
   references.qualified[ 'Other' ] = { 'open' }

   assert PythonUnusedMethodUsage.is_method_used(
      _method( 'Zoo', 'open' ),
      references,
      [
         ClassFamily( 'Zoo', { 'Zoo' } ),
         ClassFamily( 'Other', { 'Other' } ),
      ] ) == False


def Test_IsMethodUsed_TestNoReferences_ExpectUnused() -> None:
   assert PythonUnusedMethodUsage.is_method_used( _method( 'Zoo', 'open' ), MethodReferences(), [ ClassFamily( 'Zoo', { 'Zoo' } ) ] ) == False
