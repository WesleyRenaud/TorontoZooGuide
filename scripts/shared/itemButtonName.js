import { ValueNormalizer } from '../api/valueNormalizer.js';
import { Strings } from '../strings.js';
import { FormatString } from '../strings/formatString.js';

export class ItemButtonName {
   static LABEL_PARAM = 'label';
   static NAME_PARAM = 'name';

   static fromTemplate(template, itemName) {
      return FormatString.formatString(template, {
         [ItemButtonName.NAME_PARAM]: ValueNormalizer.asTrimmedString(itemName),
      });
   }

   static fromLabel(label, itemName) {
      const name = ValueNormalizer.asTrimmedString(itemName);

      if (!name) {
         return label;
      }

      return FormatString.formatString(Strings.common.itemButtonName, {
         [ItemButtonName.LABEL_PARAM]: label,
         [ItemButtonName.NAME_PARAM]: name,
      });
   }
}
