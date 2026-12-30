import { ValueNormalizer } from '../../../api/valueNormalizer.js';

export class SpeciesMatcher {
   static filterSpeciesMatches(speciesList, query, maxResults = 12) {
      const normalizedQuery = ValueNormalizer.normalizeForMatching(query);

      if (!normalizedQuery) {
         return [];
      }

      const startsWithMatches = [];
      const containsMatches = [];

      speciesList.forEach((species) => {
         const normalizedSpecies = ValueNormalizer.normalizeForMatching(species);

         if (normalizedSpecies.startsWith(normalizedQuery)) {
            startsWithMatches.push(species);
         } else if (normalizedSpecies.includes(normalizedQuery)) {
            containsMatches.push(species);
         }
      });

      return [...startsWithMatches, ...containsMatches].slice(0, maxResults);
   }
}
