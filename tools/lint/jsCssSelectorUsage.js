import { JsCssStyleDefinition } from './jsCssStyleDefinition.js';
import { JsCssStyleUsage } from './jsCssStyleUsage.js';
import fs from 'node:fs';
import path from 'node:path';


export class JsCssSelectorUsage {
   static VOID_TAGS = [
      'br',
      'hr',
      'img',
      'input',
      'link',
      'meta',
   ];


   static productionFiles() {
      return JsCssStyleUsage.PRODUCTION_DIRS.flatMap(dir => (
         JsCssStyleUsage.walkFiles(path.join(JsCssStyleUsage.ROOT, dir))
      ));
   }


   static parseSelector(selector) {
      const stripped = selector
         .replace(/:(?:not|has|where|is)\([^)]*\)/g, '')
         .replace(/::?[A-Za-z-]+(?:\([^)]*\))?/g, '')
         .replace(/\[[^\]]*\]/g, '')
         .replace(/\*/g, ' ')
         .trim();

      if (!stripped) {
         return [];
      }

      return stripped.split(/\s*[>+~]\s*|\s+/).filter(Boolean).map(compound => {
         const tagMatch = compound.match(/^([A-Za-z][\w-]*)/);
         const idMatch = compound.match(/#([A-Za-z][\w-]*)/);

         return {
            tag: tagMatch ? tagMatch[1].toLowerCase() : null,
            id: idMatch ? idMatch[1] : null,
            classes: [...compound.matchAll(/\.([A-Za-z_][\w-]*)/g)].map(match => match[1]),
         };
      });
   }


   static isStructured(compounds) {
      return compounds.length > 1
         || compounds.some(compound => (
            compound.classes.length >= 2 || compound.tag || compound.id
         ));
   }


   static readMarkup(source) {
      const elements = [];
      const stack = [];
      const tagPattern = /<\/?([A-Za-z][\w-]*)([^>]*)>/g;
      let match = tagPattern.exec(source);

      while (match) {
         const full = match[0];
         const tag = match[1].toLowerCase();

         if (full.startsWith('</')) {
            while (stack.length > 0 && stack[stack.length - 1].tag !== tag) {
               stack.pop();
            }

            stack.pop();
            match = tagPattern.exec(source);
            continue;
         }

         const classMatch = match[2].match(/\bclass\s*=\s*"([^"]*)"/);
         const idMatch = match[2].match(/\bid\s*=\s*"([^"]*)"/);
         const element = {
            tag,
            id: idMatch ? idMatch[1] : null,
            classes: new Set((classMatch ? classMatch[1] : '').split(/\s+/).filter(Boolean)),
            ancestors: stack.map(ancestor => ({
               tag: ancestor.tag,
               id: ancestor.id,
               classes: ancestor.classes,
            })),
         };

         elements.push(element);

         if (!this.VOID_TAGS.includes(tag) && !full.endsWith('/>')) {
            stack.push(element);
         }

         match = tagPattern.exec(source);
      }

      return elements;
   }


   static classNames(value) {
      return value
         .replace(/\$\{[^}]+\}/g, ' ')
         .trim()
         .split(/\s+/)
         .filter(token => /^[A-Za-z_][\w-]*$/.test(token));
   }


   static addClassSet(classSets, value) {
      const tokens = this.classNames(value);

      if (tokens.length > 0) {
         classSets.push(new Set(tokens));
      }
   }


   static collectJsUsage(text, classSets, addedClasses, createdTags, assignedIds, definedClasses) {
      [...text.matchAll(/createElement(?:NS)?\(\s*(?:[^,'"]+,\s*)?['"]([A-Za-z][\w-]*)['"]/g)].forEach(match => {
         createdTags.add(match[1].toLowerCase());
      });
      [...text.matchAll(/(?:createSvgNode|\bel)\(\s*['"]([A-Za-z][\w-]*)['"]/g)].forEach(match => {
         createdTags.add(match[1].toLowerCase());
      });
      const addsClasses = /classList(?:\?\.|\.)(?:add|toggle)/.test(text);

      [...text.matchAll(/['"]([A-Za-z_][\w-]*(?:\s+[A-Za-z_][\w-]*)*)['"]/g)].forEach(match => {
         const tokens = this.classNames(match[1]);

         if (tokens.some(token => definedClasses.has(token))) {
            this.addClassSet(classSets, match[1]);
            tokens.forEach(token => {
               if (definedClasses.has(token) && (!token.includes('-') || addsClasses)) {
                  addedClasses.add(token);
               }
            });
         }
      });
      [...text.matchAll(/`([^`]+)`/g)].forEach(match => {
         const tokens = this.classNames(match[1]);

         if (tokens.some(token => definedClasses.has(token))) {
            this.addClassSet(classSets, match[1]);
         }
      });
      [...text.matchAll(/classList(?:\?\.|\.)(?:add|toggle|remove)\(([^)]*)\)/g)].forEach(match => {
         [...match[1].matchAll(/['"]([A-Za-z_][\w-]*)['"]/g)].forEach(classMatch => {
            addedClasses.add(classMatch[1]);
         });
      });
      [...text.matchAll(/(?:CLASS|Class)\s*[:=]\s*['"]([A-Za-z_][\w-]*)['"]/g)].forEach(match => {
         addedClasses.add(match[1]);
      });
      [...text.matchAll(/\b(?:id|[A-Za-z]*Id|[A-Z0-9_]*ID)\s*[:=]\s*['"]([A-Za-z][\w-]*)['"]/g)].forEach(match => {
         assignedIds.add(match[1]);
      });
   }


   static readUsage() {
      const files = this.productionFiles();
      const productionText = JsCssStyleUsage.productionText();
      const markup = files
         .filter(fullPath => fullPath.endsWith('.html') || fullPath.endsWith('.svg'))
         .flatMap(fullPath => this.readMarkup(fs.readFileSync(fullPath, 'utf8')));
      const classSets = [];
      const addedClasses = new Set();
      const createdTags = new Set();
      const assignedClasses = new Set();
      const assignedIds = new Set();
      const definedClasses = new Set(
         JsCssStyleDefinition.readAll()
            .filter(definition => definition.kind === 'class')
            .map(definition => definition.name)
      );
      const presentPrefixes = JsCssStyleUsage.DYNAMIC_CLASS_PREFIXES.filter(prefix => (
         productionText.includes(prefix)
      ));

      markup.forEach(element => {
         element.classes.forEach(className => assignedClasses.add(className));

         if (element.id) {
            assignedIds.add(element.id);
         }
      });

      files.forEach(fullPath => {
         if (fullPath.endsWith('.html') || fullPath.endsWith('.svg')) {
            return;
         }

         this.collectJsUsage(
            fs.readFileSync(fullPath, 'utf8'),
            classSets,
            addedClasses,
            createdTags,
            assignedIds,
            definedClasses
         );
      });

      classSets.forEach(classSet => {
         classSet.forEach(className => assignedClasses.add(className));
      });
      addedClasses.forEach(className => assignedClasses.add(className));

      return {
         markup,
         classSets,
         addedClasses,
         createdTags,
         assignedClasses,
         assignedIds,
         presentPrefixes,
      };
   }


   static allowedClass(className, usage) {
      return JsCssStyleUsage.VENDOR_CLASSES.includes(className)
         || usage.presentPrefixes.some(prefix => className.startsWith(prefix));
   }


   static classAssigned(className, usage) {
      return usage.assignedClasses.has(className) || this.allowedClass(className, usage);
   }


   static compoundMatches(compound, element, usage) {
      if (compound.tag && compound.tag !== element.tag) {
         return false;
      }

      if (compound.id && compound.id !== element.id) {
         return false;
      }

      return compound.classes.every(className => (
         element.classes.has(className)
         || usage.addedClasses.has(className)
         || this.allowedClass(className, usage)
      ));
   }


   static markupMatches(compounds, usage) {
      return usage.markup.some(element => {
         if (!this.compoundMatches(compounds[compounds.length - 1], element, usage)) {
            return false;
         }

         let ancestorIndex = element.ancestors.length - 1;

         for (let index = compounds.length - 2; index >= 0; index -= 1) {
            let found = false;

            while (ancestorIndex >= 0) {
               const ancestor = element.ancestors[ancestorIndex];
               ancestorIndex -= 1;

               if (this.compoundMatches(compounds[index], ancestor, usage)) {
                  found = true;
                  break;
               }
            }

            if (!found) {
               return false;
            }
         }

         return true;
      });
   }


   static assignedCombination(classes, usage) {
      if (classes.some(className => this.allowedClass(className, usage))) {
         return classes.every(className => this.classAssigned(className, usage));
      }

      const baseClasses = classes.filter(className => !usage.addedClasses.has(className));

      if (baseClasses.length === 0) {
         return classes.every(className => this.classAssigned(className, usage));
      }

      return usage.classSets.some(classSet => (
         baseClasses.every(className => classSet.has(className))
      ));
   }


   static ancestorsAssigned(compounds, usage) {
      return compounds.slice(0, -1).every(ancestor => (
         ancestor.classes.every(className => this.classAssigned(className, usage))
         && (!ancestor.id || usage.assignedIds.has(ancestor.id))
      ));
   }


   static selectorUsed(selector, usage) {
      const compounds = this.parseSelector(selector);

      if (compounds.length === 0 || !this.isStructured(compounds)) {
         return true;
      }

      if (this.markupMatches(compounds, usage)) {
         return true;
      }

      if (!this.ancestorsAssigned(compounds, usage)) {
         return false;
      }

      const subject = compounds[compounds.length - 1];

      if (subject.classes.length > 0) {
         return this.assignedCombination(subject.classes, usage);
      }

      if (subject.id) {
         return usage.assignedIds.has(subject.id);
      }

      return Boolean(subject.tag && usage.createdTags.has(subject.tag));
   }
}
