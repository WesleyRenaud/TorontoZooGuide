import * as espree from 'espree';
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

   static FIXTURE_CLOCK_RE = /^\d{1,2}:\d{2}(?: [AP]M)?$/;

   static DISPLAY_CLOCK_RE = /(?<!\d)(?:0?[1-9]|1[0-2]):[0-5]\d(?::[0-5]\d)? [AP]M\b/g;

   static DISPLAY_CLOCK_ORACLES = new Set([
      'tests/scripts/shared/zooClockTimeHelper.test.mjs',
   ]);

   static DISPLAY_DATE_RE = /(?<![A-Za-z])(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, \d{4}/g;

   static DISPLAY_DATE_ORACLES = new Set([
      'tests/scripts/visitDates/visitDateFormatter.test.mjs',
   ]);

   static DATE_KEY_RE = /(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)/g;

   static DATE_KEY_ORACLES = new Set([
      'tests/scripts/visitDates/visitDateValidator.test.mjs',
   ]);

   static TIME_KEY_RE = /(?<!\d)(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?(?![:\d]| ?[AaPp][Mm])/g;

   static TIME_KEY_ORACLES = new Set([
      'tests/scripts/shared/zooClockTimeHelper.test.mjs',
   ]);

   static FIXTURE_DATE_RE = /^\d{4}-\d{2}-\d{2}$/;

   static FIXTURE_SQL_RE = /\b(?:SELECT|INSERT|UPDATE|DELETE|FROM|VALUES)\b/i;

   static KEYWORDS = new Set([
      'await', 'break', 'case', 'catch', 'class', 'const', 'continue', 'debugger',
      'default', 'delete', 'do', 'else', 'enum', 'export', 'extends', 'false',
      'finally', 'for', 'function', 'if', 'implements', 'import', 'in', 'instanceof',
      'interface', 'let', 'new', 'null', 'package', 'private', 'protected', 'public',
      'return', 'static', 'super', 'switch', 'this', 'throw', 'true', 'try', 'typeof',
      'var', 'void', 'while', 'with', 'yield',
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

   static fixtureLiteralKind(value) {
      if (this.FIXTURE_CLOCK_RE.test(value)) {
         return 'clock';
      }

      if (this.FIXTURE_DATE_RE.test(value)) {
         return 'date';
      }

      if (value.includes('\n') || this.FIXTURE_SQL_RE.test(value)) {
         return null;
      }

      const words = value.match(/[A-Za-z0-9]+/g) ?? [];

      if (!value.includes(' ') || words.length === 0 || Math.max(...words.map(word => word.length)) < 2) {
         return null;
      }

      if (![...value].some(character => /\p{L}/u.test(character))) {
         return null;
      }

      return 'phrase';
   }

   static parseModule(source) {
      return espree.parse(source, {
         ecmaVersion: 'latest',
         sourceType: 'module',
         range: true,
         loc: true,
      });
   }

   static walk(node, visit, ancestors = []) {
      visit(node, ancestors);
      const keys = espree.VisitorKeys[node.type] ?? [];

      keys.forEach(key => {
         const child = node[key];

         if (Array.isArray(child)) {
            child.forEach(item => {
               if (item && typeof item.type === 'string') {
                  this.walk(item, visit, [...ancestors, node]);
               }
            });
            return;
         }

         if (child && typeof child.type === 'string') {
            this.walk(child, visit, [...ancestors, node]);
         }
      });
   }

   static stringValue(node) {
      if (!node) {
         return null;
      }

      if (node.type === 'Literal' && typeof node.value === 'string') {
         return node.value;
      }

      if (node.type === 'TemplateLiteral' && node.expressions.length === 0) {
         return node.quasis[0]?.value.cooked ?? null;
      }

      return null;
   }

   static collectFixtureLiterals(program) {
      const literals = [];
      const skippedAncestors = new Set([
         'ImportDeclaration',
         'ImportExpression',
         'ExportAllDeclaration',
         'ExportNamedDeclaration',
         'TaggedTemplateExpression',
      ]);

      this.walk(program, (node, ancestors) => {
         const value = this.stringValue(node);

         if (value == null || !this.fixtureLiteralKind(value)) {
            return;
         }

         if (ancestors.some(ancestor => skippedAncestors.has(ancestor.type))) {
            return;
         }

         const parent = ancestors[ancestors.length - 1] ?? null;

         if (this.isTestTitle(node, parent)) {
            return;
         }

         literals.push({
            node,
            value,
            parent,
            ancestors,
         });
      });

      return literals;
   }

   static isTestTitle(node, parent) {
      if (!parent || parent.type !== 'CallExpression' || parent.arguments[0] !== node) {
         return false;
      }

      const callee = parent.callee;
      const name = callee.type === 'Identifier' ? callee.name : null;

      return name === 'test' || name === 'it';
   }

   static simpleStringAssignments(program) {
      const assignments = [];

      program.body.forEach(statement => {
         if (statement.type !== 'VariableDeclaration' || statement.kind !== 'const') {
            return;
         }

         if (statement.declarations.length !== 1) {
            return;
         }

         const declaration = statement.declarations[0];

         if (declaration.id.type !== 'Identifier') {
            return;
         }

         const value = this.stringValue(declaration.init);

         if (value == null) {
            return;
         }

         assignments.push({
            name: declaration.id.name,
            value,
            statement,
            init: declaration.init,
         });
      });

      return assignments;
   }

   static collectPatternNames(pattern, names) {
      if (!pattern) {
         return;
      }

      if (pattern.type === 'Identifier') {
         names.add(pattern.name);
         return;
      }

      if (pattern.type === 'RestElement') {
         this.collectPatternNames(pattern.argument, names);
         return;
      }

      if (pattern.type === 'AssignmentPattern') {
         this.collectPatternNames(pattern.left, names);
         return;
      }

      if (pattern.type === 'ArrayPattern') {
         pattern.elements.forEach(element => this.collectPatternNames(element, names));
         return;
      }

      if (pattern.type === 'ObjectPattern') {
         pattern.properties.forEach(property => {
            if (property.type === 'RestElement') {
               this.collectPatternNames(property.argument, names);
               return;
            }

            this.collectPatternNames(property.value, names);
         });
      }
   }

   static bindingNames(program) {
      const names = new Set();

      this.walk(program, node => {
         if (node.type === 'VariableDeclarator') {
            this.collectPatternNames(node.id, names);
         }

         if (node.type === 'FunctionDeclaration'
            || node.type === 'FunctionExpression'
            || node.type === 'ClassDeclaration') {
            this.collectPatternNames(node.id, names);
         }

         if (node.type === 'FunctionDeclaration'
            || node.type === 'FunctionExpression'
            || node.type === 'ArrowFunctionExpression') {
            node.params.forEach(param => this.collectPatternNames(param, names));
         }

         if (node.type === 'CatchClause') {
            this.collectPatternNames(node.param, names);
         }

         if (node.type === 'ImportSpecifier'
            || node.type === 'ImportDefaultSpecifier'
            || node.type === 'ImportNamespaceSpecifier') {
            names.add(node.local.name);
         }
      });

      return names;
   }

   static scopeBindsName(node, name) {
      const names = new Set();

      if (node.type === 'FunctionDeclaration'
         || node.type === 'FunctionExpression'
         || node.type === 'ArrowFunctionExpression') {
         node.params.forEach(param => this.collectPatternNames(param, names));
      } else if (node.type === 'CatchClause') {
         this.collectPatternNames(node.param, names);
      } else if (node.type === 'BlockStatement' || node.type === 'StaticBlock') {
         node.body.forEach(statement => {
            if (statement.type !== 'VariableDeclaration') {
               return;
            }

            statement.declarations.forEach(declarator => this.collectPatternNames(declarator.id, names));
         });
      } else if (node.type === 'ForStatement' && node.init?.type === 'VariableDeclaration') {
         node.init.declarations.forEach(declarator => this.collectPatternNames(declarator.id, names));
      } else if ((node.type === 'ForInStatement' || node.type === 'ForOfStatement')
         && node.left?.type === 'VariableDeclaration') {
         node.left.declarations.forEach(declarator => this.collectPatternNames(declarator.id, names));
      }

      return names.has(name);
   }

   static nameIsShadowed(name, literal) {
      const parent = literal.parent;

      if (parent?.type === 'VariableDeclarator' && parent.init === literal.node) {
         const names = new Set();
         this.collectPatternNames(parent.id, names);

         if (names.has(name)) {
            return true;
         }
      }

      return literal.ancestors.some(ancestor => this.scopeBindsName(ancestor, name));
   }

   static constantName(kind, value, taken) {
      let base;

      if (kind === 'clock') {
         base = `TIME_${value.replaceAll(':', '_').replaceAll(' ', '_')}`;
      } else if (kind === 'date') {
         base = `DATE_${value.replaceAll('-', '_')}`;
      } else {
         const folded = value.normalize('NFKD').replace(/\p{M}/gu, '');
         const words = folded.match(/[A-Za-z0-9]+/g) ?? [];
         base = words.join('_').toUpperCase();

         if (base.length > 50) {
            base = base.slice(0, 50).replace(/_+$/, '');
         }

         if (!base || /^[0-9]/.test(base)) {
            base = `TEXT_${base}`.replace(/_+$/, '');
         }
      }

      let name = base;
      let suffix = 2;

      while (taken.has(name) || this.KEYWORDS.has(name) || !/^[A-Za-z_$][\w$]*$/.test(name)) {
         name = `${base}_${suffix}`;
         suffix += 1;
      }

      taken.add(name);
      return name;
   }

   static repeatedFixturePlan(program) {
      const grouped = new Map();

      this.collectFixtureLiterals(program).forEach(literal => {
         const entries = grouped.get(literal.value) ?? [];
         entries.push(literal);
         grouped.set(literal.value, entries);
      });

      const assignments = this.simpleStringAssignments(program);
      const taken = this.bindingNames(program);
      const plan = new Map();

      grouped.forEach((literals, value) => {
         if (literals.length < 2) {
            return;
         }

         const keeper = assignments.find(assignment => assignment.value === value) ?? null;
         const keeperIsShadowed = keeper && literals.some(literal => (
            literal.node !== keeper.init && this.nameIsShadowed(keeper.name, literal)
         ));

         if (keeper && !keeperIsShadowed) {
            plan.set(value, {
               name: keeper.name,
               keeper,
               literals,
            });
            return;
         }

         plan.set(value, {
            name: this.constantName(this.fixtureLiteralKind(value), value, taken),
            keeper: null,
            literals,
         });
      });

      return plan;
   }

   static firstDefinitionStart(program) {
      const statement = program.body.find(item => (
         item.type === 'FunctionDeclaration'
         || item.type === 'ClassDeclaration'
         || item.type === 'ExpressionStatement'
      ));

      return statement?.range[0] ?? null;
   }

   static executesAtImport(literal) {
      return !literal.ancestors.some(ancestor => (
         ancestor.type === 'FunctionDeclaration'
         || ancestor.type === 'FunctionExpression'
         || ancestor.type === 'ArrowFunctionExpression'
      ));
   }

   static keeperMustMove(keeper, literals, program) {
      const firstDefinition = this.firstDefinitionStart(program);

      return literals.some(literal => (
         literal.node !== keeper.init
         && literal.node.range[0] < keeper.statement.range[0]
         && this.executesAtImport(literal)
      )) || (
         firstDefinition != null
         && keeper.statement.range[0] >= firstDefinition
      );
   }

   static lineStartIndex(source, line) {
      if (line <= 1) {
         return 0;
      }

      let currentLine = 1;

      for (let index = 0; index < source.length; index += 1) {
         if (source[index] !== '\n') {
            continue;
         }

         currentLine += 1;

         if (currentLine === line) {
            return index + 1;
         }
      }

      return source.length;
   }

   static statementSpan(source, statement) {
      return [
         this.lineStartIndex(source, statement.loc.start.line),
         this.lineStartIndex(source, statement.loc.end.line + 1),
      ];
   }

   static quoteLiteral(value) {
      if (!value.includes("'") && !value.includes('\\')) {
         return `'${value}'`;
      }

      if (!value.includes('"') && !value.includes('\\')) {
         return `"${value}"`;
      }

      const escaped = value
         .replaceAll('\\', '\\\\')
         .replaceAll('`', '\\`')
         .replaceAll('${', '\\${');

      return `\`${escaped}\``;
   }

   static replacementText(node, parent, name) {
      const isKey = parent
         && (parent.type === 'Property' || parent.type === 'MethodDefinition' || parent.type === 'PropertyDefinition')
         && parent.key === node
         && parent.computed !== true;

      if (isKey) {
         return `[${name}]`;
      }

      return name;
   }

   static insertOffset(source, program) {
      let end = 0;

      program.body.forEach(statement => {
         if (statement.type === 'ImportDeclaration') {
            end = statement.range[1];
         }
      });

      if (source[end] === '\n' && source[end + 1] === '\n') {
         return end + 2;
      }

      if (source[end] === '\n') {
         return end + 1;
      }

      return end;
   }

   static displayClockPieces(node) {
      if (node.type === 'Literal' && typeof node.value === 'string') {
         return [{ value: node.value, line: node.loc.start.line }];
      }

      if (node.type === 'Literal' && node.regex) {
         return [{ value: node.regex.pattern, line: node.loc.start.line }];
      }

      if (node.type === 'TemplateElement') {
         return [{
            value: node.value.cooked ?? '',
            line: node.loc.start.line,
         }];
      }

      return [];
   }

   static checkDisplayClocks(relativePath, source) {
      if (this.DISPLAY_CLOCK_ORACLES.has(relativePath)) {
         return [];
      }

      let program;

      try {
         program = this.parseModule(source);
      } catch {
         return [];
      }

      const violations = [];
      const pattern = new RegExp(this.DISPLAY_CLOCK_RE.source, 'g');

      this.walk(program, node => {
         this.displayClockPieces(node).forEach(piece => {
            pattern.lastIndex = 0;

            for (const match of piece.value.matchAll(pattern)) {
               const line = piece.line + piece.value.slice(0, match.index).split('\n').length - 1;
               violations.push(FormatString.formatString(LintStrings.lint.messages.handwrittenDisplayClock, {
                  path: relativePath,
                  line,
                  value: JSON.stringify(match[0]),
                  helper: 'ZooClockTimeHelper.displayString',
               }));
            }
         });
      });

      return violations;
   }

   static checkDisplayDates(relativePath, source) {
      if (this.DISPLAY_DATE_ORACLES.has(relativePath)) {
         return [];
      }

      let program;

      try {
         program = this.parseModule(source);
      } catch {
         return [];
      }

      const violations = [];
      const pattern = new RegExp(this.DISPLAY_DATE_RE.source, 'g');

      this.walk(program, node => {
         this.displayClockPieces(node).forEach(piece => {
            pattern.lastIndex = 0;

            for (const match of piece.value.matchAll(pattern)) {
               const line = piece.line + piece.value.slice(0, match.index).split('\n').length - 1;
               violations.push(FormatString.formatString(LintStrings.lint.messages.handwrittenDisplayDate, {
                  path: relativePath,
                  line,
                  value: JSON.stringify(match[0]),
                  helper: 'VisitDateFormatter.displayMonthDayYear',
               }));
            }
         });
      });

      return violations;
   }

   static dateKeyIsReal(text) {
      const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(text);

      if (!match) {
         return false;
      }

      const year = Number(match[1]);
      const month = Number(match[2]);
      const day = Number(match[3]);
      const value = new Date(year, month - 1, day);

      return value.getFullYear() === year
         && value.getMonth() === month - 1
         && value.getDate() === day;
   }

   static checkDateKeys(relativePath, source) {
      if (this.DATE_KEY_ORACLES.has(relativePath)) {
         return [];
      }

      let program;

      try {
         program = this.parseModule(source);
      } catch {
         return [];
      }

      const violations = [];
      const pattern = new RegExp(this.DATE_KEY_RE.source, 'g');

      this.walk(program, node => {
         this.displayClockPieces(node).forEach(piece => {
            pattern.lastIndex = 0;

            for (const match of piece.value.matchAll(pattern)) {
               if (!this.dateKeyIsReal(match[0])) {
                  continue;
               }

               const line = piece.line + piece.value.slice(0, match.index).split('\n').length - 1;
               violations.push(FormatString.formatString(LintStrings.lint.messages.handwrittenDateKey, {
                  path: relativePath,
                  line,
                  value: JSON.stringify(match[0]),
                  helper: 'VisitDateValidator.isoDateString',
               }));
            }
         });
      });

      return violations;
   }

   static checkTimeKeys(relativePath, source) {
      if (this.TIME_KEY_ORACLES.has(relativePath)) {
         return [];
      }

      let program;

      try {
         program = this.parseModule(source);
      } catch {
         return [];
      }

      const violations = [];
      const pattern = new RegExp(this.TIME_KEY_RE.source, 'g');

      this.walk(program, node => {
         this.displayClockPieces(node).forEach(piece => {
            pattern.lastIndex = 0;

            for (const match of piece.value.matchAll(pattern)) {
               const line = piece.line + piece.value.slice(0, match.index).split('\n').length - 1;
               violations.push(FormatString.formatString(LintStrings.lint.messages.handwrittenTimeKey, {
                  path: relativePath,
                  line,
                  value: JSON.stringify(match[0]),
                  helper: 'ZooClockTimeHelper.timeKeyString',
               }));
            }
         });
      });

      return violations;
   }

   static checkRepeatedFixtureLiterals(relativePath, source) {
      let program;

      try {
         program = this.parseModule(source);
      } catch (error) {
         return [FormatString.formatString(LintStrings.lint.messages.syntaxError, {
            path: relativePath,
            error,
         })];
      }

      const violations = [];

      this.repeatedFixturePlan(program).forEach(entry => {
         const move = entry.keeper ? this.keeperMustMove(entry.keeper, entry.literals, program) : false;

         entry.literals.forEach(literal => {
            if (entry.keeper && literal.node === entry.keeper.init && !move) {
               return;
            }

            violations.push(FormatString.formatString(LintStrings.lint.messages.repeatedFixtureLiteral, {
               path: relativePath,
               line: literal.node.loc.start.line,
               value: JSON.stringify(literal.value),
            }));
         });
      });

      return violations;
   }

   static fixRepeatedFixtureLiterals(fullPath) {
      const source = fs.readFileSync(fullPath, 'utf8');
      let program;

      try {
         program = this.parseModule(source);
      } catch {
         return;
      }

      const plan = this.repeatedFixturePlan(program);

      if (plan.size === 0) {
         return;
      }

      const edits = [];
      const inserted = [];

      plan.forEach((entry, value) => {
         const move = entry.keeper ? this.keeperMustMove(entry.keeper, entry.literals, program) : false;

         if (!entry.keeper) {
            inserted.push(`const ${entry.name} = ${this.quoteLiteral(value)};`);
         } else if (move) {
            const [start, end] = this.statementSpan(source, entry.keeper.statement);
            inserted.push(source.slice(start, end).replace(/^\n+|\n+$/g, ''));
            edits.push({ start, end, text: '' });
         }

         entry.literals.forEach(literal => {
            if (entry.keeper && literal.node === entry.keeper.init) {
               return;
            }

            const [start, end] = literal.node.range;
            edits.push({
               start,
               end,
               text: this.replacementText(literal.node, literal.parent, entry.name),
            });
         });
      });

      if (edits.length === 0 && inserted.length === 0) {
         return;
      }

      edits.sort((left, right) => left.start - right.start);

      for (let index = 1; index < edits.length; index += 1) {
         if (edits[index - 1].end > edits[index].start) {
            return;
         }
      }

      let updated = source;

      for (let index = edits.length - 1; index >= 0; index -= 1) {
         const edit = edits[index];
         updated = `${updated.slice(0, edit.start)}${edit.text}${updated.slice(edit.end)}`;
      }

      if (inserted.length > 0) {
         let insertAt = this.insertOffset(source, program);
         let delta = 0;

         edits.forEach(edit => {
            if (edit.start >= insertAt) {
               return;
            }

            delta += edit.text.length - (edit.end - edit.start);
         });

         insertAt += delta;
         let block = `${inserted
            .sort((left, right) => {
               const leftName = left.match(/const\s+([A-Za-z0-9_$]+)/)?.[1] ?? left;
               const rightName = right.match(/const\s+([A-Za-z0-9_$]+)/)?.[1] ?? right;
               return leftName < rightName ? -1 : 1;
            })
            .join('\n')}\n`;

         if (insertAt > 0 && updated[insertAt - 1] === '\n' && updated.slice(insertAt - 2, insertAt) !== '\n\n') {
            block = `\n${block}`;
         }

         const followsConstant = updated.slice(insertAt).startsWith('const ');

         if (insertAt < updated.length && updated[insertAt] !== '\n' && !followsConstant) {
            block = `${block}\n`;
         }

         updated = `${updated.slice(0, insertAt)}${block}${updated.slice(insertAt)}`;
      }

      if (updated !== source) {
         fs.writeFileSync(fullPath, updated);
      }
   }

   static checkFile(fullPath) {
      const relativePath = this.toPosix(path.relative(this.ROOT, fullPath));
      const source = fs.readFileSync(fullPath, 'utf8');
      const violations = this.checkFileName(relativePath);

      violations.push(...this.checkDisplayClocks(relativePath, source));
      violations.push(...this.checkDisplayDates(relativePath, source));
      violations.push(...this.checkDateKeys(relativePath, source));
      violations.push(...this.checkTimeKeys(relativePath, source));
      violations.push(...this.checkRepeatedFixtureLiterals(relativePath, source));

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
      const testFiles = this.walkTestFiles(testsDir);
      const violations = [];

      if (process.argv.includes('--fix')) {
         testFiles.forEach(fullPath => {
            this.fixRepeatedFixtureLiterals(fullPath);
         });
      }

      testFiles.forEach(fullPath => {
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
