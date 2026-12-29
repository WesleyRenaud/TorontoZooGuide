import assert from 'node:assert/strict';
import test from 'node:test';

import { FormatString } from '../../../../scripts/strings/formatString.js';
import { LintStrings } from '../../../../scripts/strings/lintStrings.js';
import { JsUnitTestSpacingStyle } from '../../../../tools/lint/jsUnitTestSpacingStyle.js';


const SPACING_PATH = 'invalidSpacing.test.mjs';


test('Test_CheckTestSpacing_TestTwoBlankLines_ExpectNoViolations', () => {
   const source = "test('Test_A', () => {});\n\n\ntest('Test_B', () => {});\n";

   const violations = JsUnitTestSpacingStyle.checkTestSpacing('valid.test.mjs', source);

   assert.deepEqual(violations, []);
});


test('Test_CheckTestSpacing_TestIncorrectSpacing_ExpectSpacingViolations', () => {
   const source = "import test from 'node:test';\ntest('Test_A', () => {});\n\ntest('Test_B', () => {});\n\n\n\ntest('Test_C', () => {});\ntest('Test_D', () => {});\n";

   const violations = JsUnitTestSpacingStyle.checkTestSpacing(SPACING_PATH, source);

   assert.deepEqual(violations, [
      FormatString.formatString(LintStrings.lint.messages.blankLinesBetweenTests, {
         path: SPACING_PATH,
         line: 4,
         count: 1,
      }),
      FormatString.formatString(LintStrings.lint.messages.blankLinesBetweenTests, {
         path: SPACING_PATH,
         line: 8,
         count: 3,
      }),
      FormatString.formatString(LintStrings.lint.messages.blankLinesBetweenTests, {
         path: SPACING_PATH,
         line: 9,
         count: 0,
      }),
   ]);
});


test('Test_CheckTestSpacing_TestPrecedingComment_ExpectSpacingBeforeComment', () => {
   const source = "test('Test_A', () => {});\n\n\n// Describes the next test.\ntest('Test_B', () => {});\n";

   const violations = JsUnitTestSpacingStyle.checkTestSpacing('comment.test.mjs', source);

   assert.deepEqual(violations, []);
});


test('Test_CheckTestSpacing_TestTemplateAndNestedCalls_ExpectOnlyTopLevelTestsChecked', () => {
   const source = "const _fixture = `\ntext\n\ntest('Test_Template', () => {});\n`;\n\ntest('Test_A', () => {\ntest('Test_Nested', () => {});\n});\n\n\ntest('Test_B', () => {});\n";

   const violations = JsUnitTestSpacingStyle.checkTestSpacing('nested.test.mjs', source);

   assert.deepEqual(violations, []);
});


test('Test_CheckTestSpacing_TestSyntaxError_ExpectCheckSkipped', () => {
   const source = "test('Test_A', () => {";

   const violations = JsUnitTestSpacingStyle.checkTestSpacing('invalid.test.mjs', source);

   assert.deepEqual(violations, []);
});
