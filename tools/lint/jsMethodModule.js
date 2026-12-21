import { JsSourceText } from './jsSourceText.js';
import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';

export class JsMethodModule {
   static ROOT = process.cwd();

   static IDENTIFIER = '[A-Za-z_$][\\w$]*';

   static METHOD_PATTERN = new RegExp(`^ {3}(static\\s+)?(?:async\\s+)?(${this.IDENTIFIER})\\s*\\(`, 'gm');

   static CLASS_PATTERN = new RegExp(`^(?:export\\s+)?class\\s+(${this.IDENTIFIER})(?:\\s+extends\\s+(${this.IDENTIFIER}))?`, 'm');

   static MEMBER_ACCESS_PATTERN = new RegExp(`(?<![\\w$])(${this.IDENTIFIER})(?=\\??\\.(${this.IDENTIFIER}))`, 'g');

   static VALUE_REFERENCE_PATTERN = new RegExp(`(?<![\\w$.])(${this.IDENTIFIER})(?![\\w$]|\\??\\.)`, 'g');

   static DECLARATION_LINE_PATTERN = /^(?:import\b.*|(?:export\s+)?class\b.*)$/gm;

   static MEMBER_NAME_PATTERN = new RegExp(`\\.\\s*(${this.IDENTIFIER})`, 'g');

   static STRING_LITERAL_PATTERN = new RegExp(`['"\`](${this.IDENTIFIER})['"\`]`, 'g');

   static NON_METHOD_NAMES = new Set(['constructor', 'if', 'for', 'while', 'switch', 'catch', 'function', 'return']);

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

   static readModule(fullPath) {
      const source = fs.readFileSync(fullPath, 'utf8');
      const classMatch = source.match(this.CLASS_PATTERN);
      const memberAccesses = [...source.matchAll(this.MEMBER_ACCESS_PATTERN)].map(match => ({
         owner: match[1],
         member: match[2],
      }));
      const methods = [...source.matchAll(this.METHOD_PATTERN)]
         .filter(match => !this.NON_METHOD_NAMES.has(match[2]))
         .map(match => ({
            name: match[2],
            isStatic: Boolean(match[1]),
            line: JsSourceText.lineNumberAtIndex(source, match.index),
         }));

      return {
         relativePath: this.toPosix(path.relative(this.ROOT, fullPath)),
         className: classMatch ? classMatch[1] : null,
         parentName: classMatch ? classMatch[2] : null,
         memberAccesses,
         memberNames: [...source.matchAll(this.MEMBER_NAME_PATTERN)].map(match => match[1]),
         valueReferences: [...source.replace(this.DECLARATION_LINE_PATTERN, '').matchAll(this.VALUE_REFERENCE_PATTERN)]
            .map(match => match[1]),
         stringLiterals: [...source.matchAll(this.STRING_LITERAL_PATTERN)].map(match => match[1]),
         methods,
      };
   }

   static readAll() {
      return ['scripts', 'tools/lint', 'tools/accessibility'].flatMap(dir => (
         this.walkJsFiles(path.join(this.ROOT, dir)).map(file => this.readModule(file))
      ));
   }
}
