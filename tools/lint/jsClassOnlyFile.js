import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsClassOnlyFile {
   static ROOT = process.cwd();

   static toPosix(filePath) {
      return filePath.split(path.sep).join('/');
   }

   static walkJsFiles(dir, files = []) {
      const entries = fs.readdirSync(dir, { withFileTypes: true });

      entries.forEach(entry => {
         const fullPath = path.join(dir, entry.name);

         if (entry.isDirectory()) {
            this.walkJsFiles(fullPath, files);
            return;
         }

         if (entry.isFile() && entry.name.endsWith('.js')) {
            files.push(fullPath);
         }
      });

      return files;
   }

   static stripComments(source) {
      let out = '';
      let i = 0;
      let state = 'code';
      let previousCode = '';

      while (i < source.length) {
         const c = source[i];
         const n = source[i + 1];

         if (state === 'code') {
            if (c === '/' && n !== '/' && n !== '*' && this.canStartRegex(previousCode)) {
               out += c;
               i++;
               let inClass = false;

               while (i < source.length) {
                  const regexCharacter = source[i];
                  out += regexCharacter;

                  if (regexCharacter === '\\') {
                     out += source[++i] || '';
                     i++;
                     continue;
                  }

                  if (regexCharacter === '[') {
                     inClass = true;
                  } else if (regexCharacter === ']') {
                     inClass = false;
                  } else if (regexCharacter === '/' && !inClass) {
                     i++;
                     break;
                  } else if (regexCharacter === '\n') {
                     break;
                  }

                  i++;
               }

               previousCode = '/';
               continue;
            }

            if (c === '/' && n === '/') {
               out += '  ';
               i += 2;
               while (i < source.length && source[i] !== '\n') {
                  out += ' ';
                  i++;
               }
               continue;
            }
            if (c === '/' && n === '*') {
               out += '  ';
               i += 2;
               while (i < source.length && !(source[i] === '*' && source[i + 1] === '/')) {
                  out += source[i] === '\n' ? '\n' : ' ';
                  i++;
               }
               out += '  ';
               i += 2;
               continue;
            }
            if (c === "'") {
               state = 'squote';
               out += c;
               i++;
               continue;
            }
            if (c === '"') {
               state = 'dquote';
               out += c;
               i++;
               continue;
            }
            if (c === '`') {
               state = 'template';
               out += c;
               i++;
               continue;
            }
            out += c;
            if (!/\s/.test(c)) {
               previousCode = c;
            }
            i++;
            continue;
         }

         if (state === 'squote') {
            out += c;
            if (c === '\\') {
               out += source[++i] || '';
               i++;
               continue;
            }
            if (c === "'") {
               state = 'code';
            }
            i++;
            continue;
         }

         if (state === 'dquote') {
            out += c;
            if (c === '\\') {
               out += source[++i] || '';
               i++;
               continue;
            }
            if (c === '"') {
               state = 'code';
            }
            i++;
            continue;
         }

         if (state === 'template') {
            out += c;
            if (c === '\\') {
               out += source[++i] || '';
               i++;
               continue;
            }
            if (c === '`') {
               state = 'code';
               i++;
               continue;
            }
            i++;
         }
      }

      return out;
   }

   static canStartRegex(previousCode) {
      return previousCode === '' || /[([{:;,=!?&|~^%*+\-<>]/.test(previousCode);
   }

   static matchBrace(source, openIdx) {
      let depth = 0;
      let state = 'code';
      let previousCode = '';
      let regexClass = false;

      for (let i = openIdx; i < source.length; i++) {
         const c = source[i];
         const next = source[i + 1];

         if (state === 'code') {
            if (c === "'" || c === '"' || c === '`') {
               state = c;
               continue;
            }

            if (c === '/' && next === '/') {
               i = source.indexOf('\n', i);
               continue;
            }

            if (c === '/' && JsClassOnlyFile.canStartRegex(previousCode)) {
               state = 'regex';
               regexClass = false;
               continue;
            }

            if (c === '{') {
               depth++;
            } else if (c === '}') {
               depth--;
               if (depth === 0) {
                  return i;
               }
            }

            if (!/\s/.test(c)) {
               previousCode = c;
            }

            continue;
         }

         if (c === '\\') {
            i++;
            continue;
         }

         if (state === 'regex') {
            if (c === '[') {
               regexClass = true;
            } else if (c === ']') {
               regexClass = false;
            } else if (c === '/' && !regexClass) {
               state = 'code';
               previousCode = '/';
            }

            continue;
         }

         if (c === state) {
            state = 'code';
            previousCode = c;
         }
      }

      return -1;
   }

   static checkFile(fullPath) {
      const relativePath = this.toPosix(path.relative(this.ROOT, fullPath));
      const source = fs.readFileSync(fullPath, 'utf8');
      const stripped = this.stripComments(source);
      const lines = stripped.split('\n');
      const violations = [];

      let phase = 'imports';
      let inImport = false;
      let classLineIndex = -1;
      let classOpenIndex = -1;

      for (let i = 0; i < lines.length; i++) {
         const line = lines[i];
         const trimmed = line.trim();

         if (!trimmed) {
            continue;
         }

         if (phase === 'imports') {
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
               phase = 'class';
               classLineIndex = i;
               classOpenIndex = stripped.indexOf('{', lines.slice(0, i).join('\n').length);
               continue;
            }

            violations.push(FormatString.formatString(LintStrings.lint.messages.classOnlyModuleCode, {
               path: relativePath,
               line: i + 1,
            }));
            return violations;
         }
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

      const classCloseIndex = this.matchBrace(stripped, classOpenIndex);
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

   static main() {
      const violations = [];

      ['scripts', 'tools/lint', 'tools/accessibility'].forEach(dir => {
         this.walkJsFiles(path.join(this.ROOT, dir)).forEach(fullPath => {
         violations.push(...this.checkFile(fullPath));
         });
      });

      if (violations.length === 0) {
         return 0;
      }

      violations.forEach(violation => {
         console.error(violation);
      });
      console.error(FormatString.formatString(LintStrings.lint.messages.foundClassOnlyViolations, {
         count: violations.length,
      }));
      return 1;
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(JsClassOnlyFile.main());
      }
   }
}
