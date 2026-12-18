import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { pathToFileURL } from 'node:url';
import { FormatString } from '../../scripts/strings/formatString.js';
import { LintStrings } from '../../scripts/strings/lintStrings.js';

export class JsNoUnusedClasses {
   static ROOT = process.cwd();

   static IDENTIFIER = '[A-Za-z_$][\\w$]*';

   static CLASS_PATTERN = new RegExp(`^(?:export\\s+)?class\\s+(${this.IDENTIFIER})`, 'm');

   static NAME_PATTERN = new RegExp(`(?<![\\w$])(${this.IDENTIFIER})(?![\\w$])`, 'g');

   static STRING_PATTERN = new RegExp(`['"\`](${this.IDENTIFIER})['"\`]`, 'g');

   static FROM_PATTERN = /\bfrom\s*['"](\.[^'"]+)['"]/g;

   static SIDE_EFFECT_IMPORT_PATTERN = /\bimport\s*['"](\.[^'"]+)['"]/g;

   static DYNAMIC_IMPORT_PATTERN = /\bimport\s*\(\s*['"](\.[^'"]+)['"]\s*\)/g;

   static SCRIPT_SRC_PATTERN = /<script\b[^>]*\bsrc=["']([^"']+)["']/gi;

   static toPosix(filePath) {
      return filePath.split(path.sep).join('/');
   }

   static walkFiles(dir, extension, files = []) {
      const entries = fs.readdirSync(dir, { withFileTypes: true });

      entries.forEach(entry => {
         const fullPath = path.join(dir, entry.name);

         if (entry.isDirectory()) {
            if (entry.name === 'node_modules') {
               return;
            }

            this.walkFiles(fullPath, extension, files);
            return;
         }

         if (entry.isFile() && entry.name.endsWith(extension)) {
            files.push(fullPath);
         }
      });

      return files;
   }

   static lineNumberAt(source, index) {
      return source.slice(0, index).split('\n').length;
   }

   static readClass(fullPath) {
      const source = fs.readFileSync(fullPath, 'utf8');
      const classMatch = source.match(this.CLASS_PATTERN);

      if (!classMatch) {
         return null;
      }

      return {
         relativePath: this.toPosix(path.relative(this.ROOT, fullPath)),
         className: classMatch[1],
         line: this.lineNumberAt(source, classMatch.index),
         source,
      };
   }

   static namesIn(source) {
      const names = new Set();

      [...source.matchAll(this.NAME_PATTERN)].forEach(match => names.add(match[1]));
      [...source.matchAll(this.STRING_PATTERN)].forEach(match => names.add(match[1]));

      return names;
   }

   static importedPaths(source, fromFile) {
      const specs = [
         ...source.matchAll(this.FROM_PATTERN),
         ...source.matchAll(this.SIDE_EFFECT_IMPORT_PATTERN),
         ...source.matchAll(this.DYNAMIC_IMPORT_PATTERN),
      ].map(match => match[1]);

      return specs
         .map(spec => this.resolveSpec(fromFile, spec))
         .filter(Boolean);
   }

   static resolveSpec(fromFile, spec) {
      const bare = spec.split('?')[0].split('#')[0];
      const resolved = path.resolve(path.dirname(fromFile), bare);
      const relativePath = this.toPosix(path.relative(this.ROOT, resolved));

      if (relativePath.startsWith('..')) {
         return null;
      }

      return relativePath;
   }

   static scriptSources(htmlPath) {
      const source = fs.readFileSync(htmlPath, 'utf8');

      return [...source.matchAll(this.SCRIPT_SRC_PATTERN)]
         .map(match => this.resolveSpec(htmlPath, match[1]))
         .filter(Boolean);
   }

   static runnerScriptPaths() {
      const runnerPath = path.join(this.ROOT, 'tools/lint/lintRunner.js');

      if (!fs.existsSync(runnerPath)) {
         return [];
      }

      const source = fs.readFileSync(runnerPath, 'utf8');

      return [...source.matchAll(/['"]([^'"]+\.js)['"]/g)].map(match => match[1]);
   }

   static nodeScriptPaths() {
      const packageJson = JSON.parse(fs.readFileSync(path.join(this.ROOT, 'package.json'), 'utf8'));
      const paths = [];
      const pattern = /\bnode\s+(\S+\.js)\b/g;

      Object.values(packageJson.scripts ?? {}).forEach(script => {
         for (const match of script.matchAll(pattern)) {
            paths.push(match[1]);
         }
      });

      return paths;
   }

   static main() {
      const pagesDir = path.join(this.ROOT, 'pages');
      const classes = ['scripts', 'tools/lint', 'tools/accessibility'].flatMap(dir => (
         this.walkFiles(path.join(this.ROOT, dir), '.js')
            .map(file => this.readClass(file))
            .filter(Boolean)
      ));
      const referencedNames = new Set();
      const referencedFiles = new Set();

      classes.forEach(definition => {
         this.namesIn(definition.source).forEach(name => {
            if (name !== definition.className) {
               referencedNames.add(name);
            }
         });
         this.importedPaths(definition.source, path.join(this.ROOT, definition.relativePath))
            .forEach(relativePath => referencedFiles.add(relativePath));
      });

      this.nodeScriptPaths().forEach(relativePath => referencedFiles.add(relativePath));
      this.runnerScriptPaths().forEach(relativePath => referencedFiles.add(relativePath));

      if (fs.existsSync(pagesDir)) {
         this.walkFiles(pagesDir, '.html').forEach(htmlPath => {
            this.scriptSources(htmlPath).forEach(relativePath => referencedFiles.add(relativePath));
         });
      }

      const violations = classes
         .filter(definition => (
            !referencedNames.has(definition.className)
            && !referencedFiles.has(definition.relativePath)
         ))
         .map(definition => FormatString.formatString(LintStrings.lint.messages.unusedClass, {
            path: definition.relativePath,
            line: definition.line,
            name: definition.className,
         }));

      if (violations.length === 0) {
         return 0;
      }

      violations.forEach(violation => {
         console.error(violation);
      });
      console.error(FormatString.formatString(LintStrings.lint.messages.foundUnusedClasses, {
         count: violations.length,
      }));
      return 1;
   }

   static {
      const entryPath = process.argv[1];

      if (entryPath && pathToFileURL(entryPath).href === import.meta.url) {
         process.exit(JsNoUnusedClasses.main());
      }
   }
}
