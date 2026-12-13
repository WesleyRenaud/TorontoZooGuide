import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';

const ROOT = process.cwd();
const IDENTIFIER = '[A-Za-z_$][\\w$]*';
const CLASS_PATTERN = new RegExp(`^(?:export\\s+)?class\\s+(${IDENTIFIER})`, 'm');
const NAME_PATTERN = new RegExp(`(?<![\\w$])(${IDENTIFIER})(?![\\w$])`, 'g');
const STRING_PATTERN = new RegExp(`['"\`](${IDENTIFIER})['"\`]`, 'g');
const FROM_PATTERN = /\bfrom\s*['"](\.[^'"]+)['"]/g;
const SIDE_EFFECT_IMPORT_PATTERN = /\bimport\s*['"](\.[^'"]+)['"]/g;
const DYNAMIC_IMPORT_PATTERN = /\bimport\s*\(\s*['"](\.[^'"]+)['"]\s*\)/g;
const SCRIPT_SRC_PATTERN = /<script\b[^>]*\bsrc=["']([^"']+)["']/gi;

function toPosix(filePath) {
   return filePath.split(path.sep).join('/');
}

function walkFiles(dir, extension, files = []) {
   const entries = fs.readdirSync(dir, { withFileTypes: true });

   entries.forEach(entry => {
      const fullPath = path.join(dir, entry.name);

      if (entry.isDirectory()) {
         if (entry.name === 'node_modules') {
            return;
         }

         walkFiles(fullPath, extension, files);
         return;
      }

      if (entry.isFile() && entry.name.endsWith(extension)) {
         files.push(fullPath);
      }
   });

   return files;
}

function lineNumberAt(source, index) {
   return source.slice(0, index).split('\n').length;
}

function readClass(fullPath) {
   const source = fs.readFileSync(fullPath, 'utf8');
   const classMatch = source.match(CLASS_PATTERN);

   if (!classMatch) {
      return null;
   }

   return {
      relativePath: toPosix(path.relative(ROOT, fullPath)),
      className: classMatch[1],
      line: lineNumberAt(source, classMatch.index),
      source,
   };
}

function namesIn(source) {
   const names = new Set();

   [...source.matchAll(NAME_PATTERN)].forEach(match => names.add(match[1]));
   [...source.matchAll(STRING_PATTERN)].forEach(match => names.add(match[1]));

   return names;
}

function importedPaths(source, fromFile) {
   const specs = [
      ...source.matchAll(FROM_PATTERN),
      ...source.matchAll(SIDE_EFFECT_IMPORT_PATTERN),
      ...source.matchAll(DYNAMIC_IMPORT_PATTERN),
   ].map(match => match[1]);

   return specs
      .map(spec => resolveSpec(fromFile, spec))
      .filter(Boolean);
}

function resolveSpec(fromFile, spec) {
   const bare = spec.split('?')[0].split('#')[0];
   const resolved = path.resolve(path.dirname(fromFile), bare);
   const relativePath = toPosix(path.relative(ROOT, resolved));

   if (relativePath.startsWith('..')) {
      return null;
   }

   return relativePath;
}

function scriptSources(htmlPath) {
   const source = fs.readFileSync(htmlPath, 'utf8');

   return [...source.matchAll(SCRIPT_SRC_PATTERN)]
      .map(match => resolveSpec(htmlPath, match[1]))
      .filter(Boolean);
}

function main() {
   const scriptsDir = path.join(ROOT, 'scripts');
   const pagesDir = path.join(ROOT, 'pages');
   const classes = walkFiles(scriptsDir, '.js')
      .map(readClass)
      .filter(Boolean);
   const referencedNames = new Set();
   const referencedFiles = new Set();

   classes.forEach(definition => {
      namesIn(definition.source).forEach(name => {
         if (name !== definition.className) {
            referencedNames.add(name);
         }
      });
      importedPaths(definition.source, path.join(ROOT, definition.relativePath))
         .forEach(relativePath => referencedFiles.add(relativePath));
   });

   if (fs.existsSync(pagesDir)) {
      walkFiles(pagesDir, '.html').forEach(htmlPath => {
         scriptSources(htmlPath).forEach(relativePath => referencedFiles.add(relativePath));
      });
   }

   const violations = classes
      .filter(definition => (
         !referencedNames.has(definition.className)
         && !referencedFiles.has(definition.relativePath)
      ))
      .map(definition => (
         `${definition.relativePath}:${definition.line}: ${definition.className} is not used outside tests`
      ));

   if (violations.length === 0) {
      return 0;
   }

   violations.forEach(violation => {
      console.error(violation);
   });
   console.error(
      `\nFound ${violations.length} unused class(es). Delete them; tests should not keep production classes alive.`
   );
   return 1;
}

process.exit(main());
