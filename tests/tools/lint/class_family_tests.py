from __future__ import annotations

from tools.lint.class_family import ClassFamily


def Test_ClassFamily_TestClassNameAndMemberNames_ExpectStoredValues() -> None:
   class_family = ClassFamily( 'Leaf', { 'Leaf', 'Mid', 'Base' } )

   assert class_family.class_name == 'Leaf'
   assert class_family.member_names == { 'Leaf', 'Mid', 'Base' }


def Test_ClassFamily_TestNoMembers_ExpectEmptyMemberNames() -> None:
   assert ClassFamily( 'Zoo', set() ).member_names == set()
