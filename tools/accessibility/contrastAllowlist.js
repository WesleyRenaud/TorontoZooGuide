import { AccessibilityConfig } from './accessibilityConfig.js';

export class ContrastAllowlist {
   static getContrastData(node) {
      if (!node || !Array.isArray(node.any)) {
         return null;
      }

      for (const check of node.any) {
         if (check && check.id === 'color-contrast' && check.data) {
            return check.data;
         }
      }

      return null;
   }

   static getTargetSelector(node) {
      if (!node || !Array.isArray(node.target) || node.target.length === 0) {
         return '';
      }

      return node.target.join(' ');
   }

   static matchesRule(rule, fg, bg, combined) {
      if (!rule.fgColors.includes(fg) || !rule.bgColors.includes(bg)) {
         return false;
      }

      for (const token of rule.tokens) {
         if (combined.includes(token)) {
            return true;
         }
      }

      return false;
   }

   static isAllowlistedContrastNode(node) {
      const data = ContrastAllowlist.getContrastData(node);

      if (!data || !data.fgColor || !data.bgColor) {
         return false;
      }

      const fg = String(data.fgColor).toLowerCase();
      const bg = String(data.bgColor).toLowerCase();
      const selector = ContrastAllowlist.getTargetSelector(node);
      let html = '';

      if (node.html) {
         html = String(node.html);
      }

      const combined = `${selector} ${html}`;

      for (const rule of AccessibilityConfig.CONTRAST_RULES) {
         if (ContrastAllowlist.matchesRule(rule, fg, bg, combined)) {
            return true;
         }
      }

      if (fg === AccessibilityConfig.WHITE && AccessibilityConfig.LIKELIHOOD_COLOR_SET.has(bg)) {
         return combined.includes('.marker') || combined.includes('class="marker');
      }

      return false;
   }
}
