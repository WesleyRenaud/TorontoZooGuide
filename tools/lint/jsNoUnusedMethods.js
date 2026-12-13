import fs from 'node:fs';
import path from 'node:path';
import process from 'node:process';

const ROOT = process.cwd();
const IDENTIFIER = '[A-Za-z_$][\\w$]*';
const METHOD_PATTERN = new RegExp(`^ {3}(static\\s+)?(?:async\\s+)?(${IDENTIFIER})\\s*\\(`, 'gm');
const CLASS_PATTERN = new RegExp(`^(?:export\\s+)?class\\s+(${IDENTIFIER})(?:\\s+extends\\s+(${IDENTIFIER}))?`, 'm');
const MEMBER_ACCESS_PATTERN = new RegExp(`(?<![\\w$])(${IDENTIFIER})(?=\\??\\.(${IDENTIFIER}))`, 'g');
const VALUE_REFERENCE_PATTERN = new RegExp(`(?<![\\w$.])(${IDENTIFIER})(?![\\w$]|\\??\\.)`, 'g');
const DECLARATION_LINE_PATTERN = /^(?:import\b.*|(?:export\s+)?class\b.*)$/gm;
const MEMBER_NAME_PATTERN = new RegExp(`\\.\\s*(${IDENTIFIER})`, 'g');
const STRING_LITERAL_PATTERN = new RegExp(`['"\`](${IDENTIFIER})['"\`]`, 'g');
const NON_METHOD_NAMES = new Set(['constructor', 'if', 'for', 'while', 'switch', 'catch', 'function', 'return']);

function toPosix(filePath) {
   return filePath.split(path.sep).join('/');
}

function walkJsFiles(dir, files = []) {
   const entries = fs.readdirSync(dir, { withFileTypes: true });

   entries.forEach(entry => {
      const fullPath = path.join(dir, entry.name);

      if (entry.isDirectory()) {
         walkJsFiles(fullPath, files);
         return;
      }

      if (entry.isFile() && entry.name.endsWith('.js')) {
         files.push(fullPath);
      }
   });

   return files;
}

function lineNumberAt(source, index) {
   return source.slice(0, index).split('\n').length;
}

function readModule(fullPath) {
   const source = fs.readFileSync(fullPath, 'utf8');
   const classMatch = source.match(CLASS_PATTERN);
   const memberAccesses = [...source.matchAll(MEMBER_ACCESS_PATTERN)].map(match => ({
      owner: match[1],
      member: match[2],
   }));
   const methods = [...source.matchAll(METHOD_PATTERN)]
      .filter(match => !NON_METHOD_NAMES.has(match[2]))
      .map(match => ({
         name: match[2],
         isStatic: Boolean(match[1]),
         line: lineNumberAt(source, match.index),
      }));

   return {
      relativePath: toPosix(path.relative(ROOT, fullPath)),
      className: classMatch ? classMatch[1] : null,
      parentName: classMatch ? classMatch[2] : null,
      memberAccesses,
      memberNames: [...source.matchAll(MEMBER_NAME_PATTERN)].map(match => match[1]),
      valueReferences: [...source.replace(DECLARATION_LINE_PATTERN, '').matchAll(VALUE_REFERENCE_PATTERN)]
         .map(match => match[1]),
      stringLiterals: [...source.matchAll(STRING_LITERAL_PATTERN)].map(match => match[1]),
      methods,
   };
}

function buildReferenceIndex(modules) {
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

function classFamily(className, modules) {
   const family = [className];

   modules.forEach(module => {
      if (module.parentName === className) {
         family.push(...classFamily(module.className, modules));
      }
   });

   return family;
}

function isStaticMethodUsed(method, module, modules, index) {
   return classFamily(module.className, modules).some(name => (
      index.qualified.has(`${name}.${method.name}`)
      || index.selfReferencesByClass.get(name).has(method.name)
   ));
}

function isMethodUsed(method, module, modules, index) {
   if (index.stringLiterals.has(method.name)) {
      return true;
   }

   if (method.isStatic && !index.valueReferences.has(module.className)) {
      return isStaticMethodUsed(method, module, modules, index);
   }

   return index.members.has(method.name);
}

function main() {
   const modules = walkJsFiles(path.join(ROOT, 'scripts')).map(readModule);
   const index = buildReferenceIndex(modules);
   const violations = [];

   modules
      .filter(module => module.className)
      .forEach(module => {
         module.methods.forEach(method => {
            if (!isMethodUsed(method, module, modules, index)) {
               violations.push(
                  `${module.relativePath}:${method.line}: ${module.className}.${method.name} is not used outside tests`
               );
            }
         });
      });

   if (violations.length === 0) {
      return 0;
   }

   violations.forEach(violation => {
      console.error(violation);
   });
   console.error(
      `\nFound ${violations.length} unused method(s). Delete them; tests should reset state through public fields or setters.`
   );
   return 1;
}

process.exit(main());
