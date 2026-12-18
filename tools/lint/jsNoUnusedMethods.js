import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsNoUnusedMethods {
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

   static lineNumberAt(source, index) {
      return source.slice(0, index).split('\n').length;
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
            line: this.lineNumberAt(source, match.index),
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

   static buildReferenceIndex(modules) {
      const qualified = new Set();
      const members = new Set();
      const valueReferences = new Set();
      const stringLiterals = new Set();
      const selfReferencesByClass = new Map();

      modules.forEach(module => {
         const selfReferences = new Set();

         module.memberAccesses.forEach(({ owner, member }) => {
            qualified.add(`${owner}.${member}`);

            if (owner === 'this' || owner === 'super') {
               selfReferences.add(member);
            }
         });
         module.memberNames.forEach(member => members.add(member));
         module.valueReferences.forEach(name => valueReferences.add(name));
         module.stringLiterals.forEach(literal => stringLiterals.add(literal));

         if (module.className) {
            selfReferencesByClass.set(module.className, selfReferences);
         }
      });

      return { qualified, members, valueReferences, stringLiterals, selfReferencesByClass };
   }

   static classFamily(className, modules) {
      const family = [className];

      modules.forEach(module => {
         if (module.parentName === className) {
            family.push(...this.classFamily(module.className, modules));
         }
      });

      return family;
   }

   static isStaticMethodUsed(method, module, modules, index) {
      return this.classFamily(module.className, modules).some(name => (
         index.qualified.has(`${name}.${method.name}`)
         || index.selfReferencesByClass.get(name).has(method.name)
      ));
   }

   static isMethodUsed(method, module, modules, index) {
      if (index.stringLiterals.has(method.name)) {
         return true;
      }

      if (method.isStatic && !index.valueReferences.has(module.className)) {
         return this.isStaticMethodUsed(method, module, modules, index);
      }

      return index.members.has(method.name);
   }

   static main() {
      const modules = ['scripts', 'tools/lint', 'tools/accessibility'].flatMap(dir => (
         this.walkJsFiles(path.join(this.ROOT, dir)).map(file => this.readModule(file))
      ));
      const index = this.buildReferenceIndex(modules);
      const violations = [];

      modules
         .filter(module => module.className)
         .forEach(module => {
            module.methods.forEach(method => {
               if (!this.isMethodUsed(method, module, modules, index)) {
                  violations.push(FormatString.formatString(LintStrings.lint.messages.unusedMethod, {
                     path: module.relativePath,
                     line: method.line,
                     owner: module.className,
                     name: method.name,
                  }));
               }
            });
         });

      if (violations.length === 0) {
         return 0;
      }

      violations.forEach(violation => {
         console.error(violation);
      });
      console.error(FormatString.formatString(LintStrings.lint.messages.foundUnusedJsMethods, {
         count: violations.length,
      }));
      return 1;
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(JsNoUnusedMethods.main());
      }
   }
}
