import { JsClassDefinition } from './jsClassDefinition.js';
import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';

export class JsClassReferenceCollector {
   static ROOT = process.cwd();

   static IDENTIFIER = '[A-Za-z_$][\\w$]*';

   static NAME_PATTERN = new RegExp(`(?<![\\w$])(${this.IDENTIFIER})(?![\\w$])`, 'g');

   static STRING_PATTERN = new RegExp(`['"\`](${this.IDENTIFIER})['"\`]`, 'g');

   static FROM_PATTERN = /\bfrom\s*['"](\.[^'"]+)['"]/g;

   static SIDE_EFFECT_IMPORT_PATTERN = /\bimport\s*['"](\.[^'"]+)['"]/g;

   static DYNAMIC_IMPORT_PATTERN = /\bimport\s*\(\s*['"](\.[^'"]+)['"]\s*\)/g;

   static SCRIPT_SRC_PATTERN = /<script\b[^>]*\bsrc=["']([^"']+)["']/gi;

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
      const relativePath = JsClassDefinition.toPosix(path.relative(this.ROOT, resolved));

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

   static collect(classes) {
      const pagesDir = path.join(this.ROOT, 'pages');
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
         JsClassDefinition.walkFiles(pagesDir, '.html').forEach(htmlPath => {
            this.scriptSources(htmlPath).forEach(relativePath => referencedFiles.add(relativePath));
         });
      }

      return { referencedNames, referencedFiles };
   }
}
