import * as espree from 'espree';

export class JsSyntaxTree {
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
}
