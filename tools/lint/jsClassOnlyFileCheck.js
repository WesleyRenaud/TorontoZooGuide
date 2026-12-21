import { JsClassBodyEnd } from './jsClassBodyEnd.js';
import { JsCommentRemover } from './jsCommentRemover.js';
import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsClassOnlyFileCheck {
   static checkFile(fullPath) {
      const relativePath = path.relative(process.cwd(), fullPath).split(path.sep).join('/');
      const source = fs.readFileSync(fullPath, 'utf8');
      const stripped = JsCommentRemover.removeComments(source);
      const lines = stripped.split('\n');
      const violations = [];

      let inImport = false;
      let classLineIndex = -1;
      let classOpenIndex = -1;

      for (let i = 0; i < lines.length; i++) {
         const line = lines[i];
         const trimmed = line.trim();

         if (!trimmed) {
            continue;
         }

         if (inImport) {
            if (trimmed.includes(';')) {
               inImport = false;
            }
            continue;
         }

         if (/^import\b/.test(trimmed)) {
            if (!trimmed.includes(';')) {
               inImport = true;
            }
            continue;
         }

         if (/^export\s+class\b/.test(trimmed)) {
            classLineIndex = i;
            classOpenIndex = stripped.indexOf('{', lines.slice(0, i).join('\n').length);
            break;
         }

         violations.push(FormatString.formatString(LintStrings.lint.messages.classOnlyModuleCode, {
            path: relativePath,
            line: i + 1,
         }));
         return violations;
      }

      if (classLineIndex < 0) {
         violations.push(FormatString.formatString(LintStrings.lint.messages.classOnlyOneExportClass, {
            path: relativePath,
         }));
         return violations;
      }

      if (classOpenIndex < 0) {
         violations.push(FormatString.formatString(LintStrings.lint.messages.classOnlyNoBody, {
            path: relativePath,
         }));
         return violations;
      }

      const classCloseIndex = JsClassBodyEnd.findClosingBrace(stripped, classOpenIndex);
      if (classCloseIndex < 0) {
         violations.push(FormatString.formatString(LintStrings.lint.messages.classOnlyNoEnd, {
            path: relativePath,
         }));
         return violations;
      }

      const afterClass = stripped.slice(classCloseIndex + 1);
      const afterTrimmed = afterClass.trim();
      if (afterTrimmed) {
         const afterLine = stripped.slice(0, classCloseIndex).split('\n').length + 1;
         violations.push(FormatString.formatString(LintStrings.lint.messages.classOnlyAfterClass, {
            path: relativePath,
            line: afterLine,
         }));
      }

      const beforeClass = stripped.slice(0, lines.slice(0, classLineIndex).join('\n').length);
      const forbiddenBefore = /(?:^|\n)\s*(?:export\s+)?(?:const|let|var|function|async\s+function|class)\b/.exec(
         beforeClass
      );
      if (forbiddenBefore) {
         const line = beforeClass.slice(0, forbiddenBefore.index).split('\n').length;
         violations.push(FormatString.formatString(LintStrings.lint.messages.classOnlyBinding, {
            path: relativePath,
            line,
         }));
      }

      const exportCount = [...stripped.matchAll(/(?:^|\n)\s*export\b/g)].length;
      if (exportCount !== 1) {
         violations.push(FormatString.formatString(LintStrings.lint.messages.classOnlyExportCount, {
            path: relativePath,
            count: exportCount,
         }));
      }

      const classExports = [...stripped.matchAll(/(?:^|\n)\s*export\s+class\b/g)];
      if (classExports.length !== 1) {
         violations.push(FormatString.formatString(LintStrings.lint.messages.classOnlyExportClassCount, {
            path: relativePath,
            count: classExports.length,
         }));
      }

      return violations;
   }
}
