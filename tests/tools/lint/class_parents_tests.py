from __future__ import annotations

from tools.lint.class_parents import ClassParents


def Test_ClassParents_TestClassNameAndParentNames_ExpectStoredValues() -> None:
   class_parents = ClassParents( 'Leaf', [ 'Mid', 'Mixin' ] )

   assert class_parents.class_name == 'Leaf'
   assert class_parents.parent_names == [ 'Mid', 'Mixin' ]


def Test_ClassParents_TestNoParents_ExpectEmptyParentNames() -> None:
   assert ClassParents( 'Zoo', [] ).parent_names == []
