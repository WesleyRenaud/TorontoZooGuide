import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsUnitTestStyle {
   static ROOT = process.cwd();

   static FULL_TEST_NAME_RE = new RegExp(LintStrings.lint.fullTestName);

   static SHORT_TEST_NAME_RE = new RegExp(LintStrings.lint.shortTestName);

   static TEST_FILE_SUFFIX = '.test.mjs';

   static PRODUCTION_PREFIXES = [
      ['tests/scripts/tools/', 'tools'],
      ['tests/scripts/', 'scripts'],
   ];

   static FILES_WITHOUT_PRODUCTION_MODULE = new Set([
      'tests/scripts/pages/pageLandmarks.test.mjs',
   ]);

   static toPosix(filePath) {
      return filePath.split(path.sep).join('/');
   }

   static walkTestFiles(dir, files = []) {
      if (!fs.existsSync(dir)) {
         return files;
      }

      const entries = fs.readdirSync(dir, { withFileTypes: true });

      entries.forEach(entry => {
         const fullPath = path.join(dir, entry.name);

         if (entry.isDirectory()) {
            this.walkTestFiles(fullPath, files);
            return;
         }

         if (entry.isFile() && entry.name.endsWith('.test.mjs')) {
            files.push(fullPath);
         }
      });

      return files;
   }

   static lineNumberAtIndex(source, index) {
      let line = 1;

      for (let i = 0; i < index && i < source.length; i += 1) {
         if (source[i] === '\n') {
            line += 1;
         }
      }

      return line;
   }

   static extractTestTitles(source) {
      const titles = [];
      const pattern = /\b(?:it|test)\s*\(\s*(['"`])([\s\S]*?)\1/g;
      let match = pattern.exec(source);

      while (match) {
         titles.push({
            title: match[2],
            index: match.index,
         });
         match = pattern.exec(source);
      }

      return titles;
   }

   static isValidTestTitle(title) {
      if (this.FULL_TEST_NAME_RE.test(title)) {
         return true;
      }

      return this.SHORT_TEST_NAME_RE.test(title);
   }

   static checkStructure(relativePath, source) {
      const violations = [];

      const describeMatch = source.match(/\btest\.describe\s*\(|(?<![\w.])describe\s*\(/);
      if (describeMatch) {
         const index = describeMatch.index ?? source.search(/\b(?:test\.)?describe\s*\(/);
         violations.push(FormatString.formatString(LintStrings.lint.messages.describeNotAllowed, {
            path: relativePath,
            line: this.lineNumberAtIndex(source, index),
         }));
      }

      const lines = source.split('\n');
      let seenTest = false;
      let depth = 0;

      lines.forEach((line, index) => {
         const lineNumber = index + 1;
         const trimmed = line.trim();
         const isTopLevel = depth === 0;

         for (const character of line) {
            if (character === '{') {
               depth += 1;
            } else if (character === '}') {
               depth = Math.max(0, depth - 1);
            }
         }

         if (!isTopLevel || !trimmed || trimmed.startsWith('//')) {
            return;
         }

         if (/^(?:test|it)\s*\(/.test(trimmed)) {
            seenTest = true;
            return;
         }

         if (!seenTest) {
            const helperFn = trimmed.match(/^(?:async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(/);
            if (helperFn && !helperFn[1].startsWith('_')) {
               violations.push(FormatString.formatString(LintStrings.lint.messages.helperNeedsUnderscore, {
                  path: relativePath,
                  line: lineNumber,
                  name: helperFn[1],
               }));
            }

            const helperConst = trimmed.match(/^const\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:function\b|\()/);
            if (helperConst && !helperConst[1].startsWith('_')) {
               violations.push(FormatString.formatString(LintStrings.lint.messages.helperNeedsUnderscore, {
                  path: relativePath,
                  line: lineNumber,
                  name: helperConst[1],
               }));
            }

            return;
         }

         if (/^installDomTestHooks\s*\(/.test(trimmed)
            || /^(?:beforeEach|afterEach|before|after)\s*\(/.test(trimmed)) {
            violations.push(FormatString.formatString(LintStrings.lint.messages.setupHooksBeforeTests, {
               path: relativePath,
               line: lineNumber,
            }));
            return;
         }

         if (/^(?:async\s+)?function\s+/.test(trimmed)
            || /^const\s+[A-Za-z_$][\w$]*\s*=\s*(?:async\s*)?(?:function\b|\()/.test(trimmed)
            || /^(?:const|let)\s+[A-Za-z_$][\w$]*\s*=/.test(trimmed)) {
            violations.push(FormatString.formatString(LintStrings.lint.messages.helpersBeforeTestCases, {
               path: relativePath,
               line: lineNumber,
            }));
         }
      });

      return violations;
   }

   static expectedProductionPath(relativePath) {
      const prefix = this.PRODUCTION_PREFIXES.find(([testPrefix]) => relativePath.startsWith(testPrefix));

      if (!prefix) {
         return null;
      }

      const [testPrefix, productionRoot] = prefix;
      const stem = relativePath.slice(testPrefix.length, -this.TEST_FILE_SUFFIX.length);

      return `${productionRoot}/${stem}.js`;
   }

   static checkFileName(relativePath) {
      if (this.FILES_WITHOUT_PRODUCTION_MODULE.has(relativePath)) {
         return [];
      }

      const productionPath = this.expectedProductionPath(relativePath);

      if (!productionPath) {
         return [FormatString.formatString(LintStrings.lint.messages.unknownTestDirectory, {
            path: relativePath,
         })];
      }

      if (fs.existsSync(path.join(this.ROOT, productionPath))) {
         return [];
      }

      return [FormatString.formatString(LintStrings.lint.messages.wrongProductionModule, {
         path: relativePath,
         productionPath,
      })];
   }

   static checkFile(fullPath) {
      const relativePath = this.toPosix(path.relative(this.ROOT, fullPath));
      const source = fs.readFileSync(fullPath, 'utf8');
      const violations = this.checkFileName(relativePath);

      this.extractTestTitles(source).forEach(({ title, index }) => {
         if (this.isValidTestTitle(title)) {
            return;
         }

         const line = this.lineNumberAtIndex(source, index);
         violations.push(FormatString.formatString(LintStrings.lint.messages.jsTestName, {
            path: relativePath,
            line,
            title,
         }));
      });

      violations.push(...this.checkStructure(relativePath, source));

      return violations;
   }

   static main() {
      const testsDir = path.join(this.ROOT, 'tests/scripts');
      const violations = [];

      this.walkTestFiles(testsDir).forEach(fullPath => {
         violations.push(...this.checkFile(fullPath));
      });

      if (violations.length === 0) {
         return 0;
      }

      violations.forEach(violation => {
         console.error(violation);
      });
      console.error(FormatString.formatString(LintStrings.lint.messages.foundUnitTestViolations, {
         count: violations.length,
      }));
      return 1;
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(JsUnitTestStyle.main());
      }
   }
}
