import { JsFixtureLiteralCollector } from './jsFixtureLiteralCollector.js';
import { JsSyntaxTree } from './jsSyntaxTree.js';

export class JsFixtureConstantName {
   static KEYWORDS = new Set([
      'await', 'break', 'case', 'catch', 'class', 'const', 'continue', 'debugger',
      'default', 'delete', 'do', 'else', 'enum', 'export', 'extends', 'false',
      'finally', 'for', 'function', 'if', 'implements', 'import', 'in', 'instanceof',
      'interface', 'let', 'new', 'null', 'package', 'private', 'protected', 'public',
      'return', 'static', 'super', 'switch', 'this', 'throw', 'true', 'try', 'typeof',
      'var', 'void', 'while', 'with', 'yield',
   ]);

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

         const value = JsFixtureLiteralCollector.stringValue(declaration.init);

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

      JsSyntaxTree.walk(program, node => {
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
}
