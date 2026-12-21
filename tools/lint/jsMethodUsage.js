export class JsMethodUsage {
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
}
