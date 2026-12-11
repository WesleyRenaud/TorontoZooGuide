import { SpeciesLinkTitleBuilder } from '../../../animals/speciesLinkTitleBuilder.js';
import { ValueNormalizer } from '../../../api/valueNormalizer.js';

export class ItemRowHelper {
   static NAME_CLASS = 'itin-panel-name';

   static resolveItemName({ name, species } = {}) {
      if (species !== undefined) {
         return species;
      }

      return name;
   }

   static readRowName(row) {
      const nameElement = row.querySelector(`.${ItemRowHelper.NAME_CLASS}`);

      if (!nameElement) {
         return '';
      }

      return ValueNormalizer.asTrimmedString(nameElement.textContent);
   }

   static createItemNameElement({
      name,
      nameSuffix = '',
      species,
      enclosureName,
      onNameClick,
      nameHref = null,
   } = {}) {
      if (species !== undefined) {
         return SpeciesLinkTitleBuilder.createAnimalTitleLinkElement({
            species,
            enclosureName,
            className: ItemRowHelper.NAME_CLASS,
            onClick: onNameClick,
            href: nameHref,
         });
      }

      return SpeciesLinkTitleBuilder.createSpeciesLinkTitleElement({
         text: name,
         suffix: nameSuffix,
         className: ItemRowHelper.NAME_CLASS,
         onClick: onNameClick,
         href: nameHref,
      });
   }
}
