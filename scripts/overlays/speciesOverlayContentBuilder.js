import { ValueNormalizer } from '../api/valueNormalizer.js';
import { DetailImageBuilder } from '../assets/detailImageBuilder.js';
import { RecoverableImage } from '../assets/recoverableImage.js';
import { Strings } from '../strings.js';

export class SpeciesOverlayContentBuilder {
   static createTextElement(tagName, className, text) {
      const element = document.createElement(tagName);
      element.className = className;
      element.textContent = text;
      return element;
   }

   static createSpeciesImage(animal) {
      const image = document.createElement('img');
      image.className = 'new-animal-image';
      image.alt = ValueNormalizer.asTrimmedString(animal.species);
      RecoverableImage.bind(image, DetailImageBuilder.buildDetailImageSrcFromParts([
         'animals',
         animal.exhibit,
         animal.species,
      ]));
      return image;
   }

   static createDetailSection(title, value) {
      const text = ValueNormalizer.asTrimmedString(value);

      if (!text) {
         return null;
      }

      const section = document.createElement('div');
      section.className = 'section';

      const heading = document.createElement('h3');
      heading.textContent = Strings.format.labelWithColon(title);

      const paragraph = document.createElement('p');
      paragraph.textContent = text;

      section.append(heading, paragraph);

      return section;
   }

   static appendIfPresent(parent, child) {
      if (child) {
         parent.appendChild(child);
      }
   }
}
