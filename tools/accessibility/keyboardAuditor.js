import { AccessibilityStrings } from '../../scripts/strings/accessibilityStrings.js';
import { FormatString } from '../../scripts/strings/formatString.js';

export class KeyboardAuditor {
   static async getActiveElementInfo(page) {
      return page.evaluate(() => {
         const active = globalThis.document.activeElement;

         if (!active) {
            return {
               tagName: '',
               id: '',
               className: '',
               role: '',
               tabIndex: null,
               isBody: true,
            };
         }

         const tagName = String(active.tagName).toLowerCase();
         let role = '';

         if (active.getAttribute('role')) {
            role = String(active.getAttribute('role'));
         }

         return {
            tagName,
            id: String(active.id),
            className: String(active.className),
            role,
            tabIndex: active.getAttribute('tabindex'),
            isBody: tagName === 'body' || tagName === 'html',
         };
      });
   }

   static async assertVisibleFocus(page, context, results) {
      results.checks += 1;
      const focusState = await page.evaluate(() => {
         const active = globalThis.document.activeElement;

         if (!active) {
            return { ok: false, kind: 'noActiveElement', tagName: '', id: '' };
         }

         const tagName = String(active.tagName).toLowerCase();

         if (tagName === 'body' || tagName === 'html') {
            return { ok: false, kind: 'focusOnRoot', tagName, id: '' };
         }

         const style = globalThis.getComputedStyle(active);
         const outlineWidth = Number.parseFloat(style.outlineWidth);
         const hasOutline = style.outlineStyle !== 'none' && !Number.isNaN(outlineWidth) && outlineWidth > 0;
         const hasBoxShadow = style.boxShadow !== 'none' && style.boxShadow !== '';

         if (hasOutline || hasBoxShadow) {
            return { ok: true, kind: '', tagName: '', id: '' };
         }

         return {
            ok: false,
            kind: 'noVisibleOutline',
            tagName,
            id: String(active.id),
         };
      });

      if (!focusState.ok) {
         let reason = FormatString.formatString(AccessibilityStrings.accessibility.messages.noVisibleOutline, {
            tagName: focusState.tagName,
            id: focusState.id,
         });

         if (focusState.kind === 'noActiveElement') {
            reason = FormatString.formatString(AccessibilityStrings.accessibility.messages.noActiveElement);
         }

         if (focusState.kind === 'focusOnRoot') {
            reason = FormatString.formatString(AccessibilityStrings.accessibility.messages.focusOnRoot, {
               tagName: focusState.tagName,
            });
         }

         results.failures.push(FormatString.formatString(AccessibilityStrings.accessibility.messages.visibleFocusMissing, {
            context,
            reason,
         }));
      }
   }

   static async assertBackgroundInert(page, context, results) {
      results.checks += 1;
      const hasInert = await page.evaluate(() => {
         const inertElements = globalThis.document.querySelectorAll('[inert]');

         return inertElements.length > 0;
      });

      if (!hasInert) {
         results.failures.push(FormatString.formatString(AccessibilityStrings.accessibility.messages.backgroundNotInert, {
            context,
         }));
      }
   }

   static async assertFocusInside(page, containerSelector, context, results) {
      results.checks += 1;
      const isInside = await page.evaluate(selector => {
         const container = globalThis.document.querySelector(selector);
         const active = globalThis.document.activeElement;

         if (!container || !active) {
            return false;
         }

         return container === active || container.contains(active);
      }, containerSelector);

      if (!isInside) {
         const info = await KeyboardAuditor.getActiveElementInfo(page);

         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.focusNotInside, {
               context,
               selector: containerSelector,
               tagName: info.tagName,
               id: info.id,
               className: info.className,
            })
         );
      }
   }

   static async assertFocusMatches(page, selector, context, results) {
      results.checks += 1;
      const matches = await page.evaluate(targetSelector => {
         const active = globalThis.document.activeElement;

         if (!active || typeof active.matches !== 'function') {
            return false;
         }

         return active.matches(targetSelector);
      }, selector);

      if (!matches) {
         const info = await KeyboardAuditor.getActiveElementInfo(page);

         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.focusNotMatching, {
               context,
               selector,
               tagName: info.tagName,
               id: info.id,
               className: info.className,
            })
         );
      }
   }

   static async assertRovingTabindex(page, itemSelector, context, results) {
      results.checks += 1;
      const counts = await page.evaluate(selector => {
         const items = Array.from(globalThis.document.querySelectorAll(selector));
         let tabZero = 0;
         let tabMinusOne = 0;

         for (const item of items) {
            const tabIndex = item.getAttribute('tabindex');

            if (tabIndex === '0') {
               tabZero += 1;
            } else if (tabIndex === '-1') {
               tabMinusOne += 1;
            }
         }

         return {
            total: items.length,
            tabZero,
            tabMinusOne,
         };
      }, itemSelector);

      if (counts.total === 0 || counts.tabZero !== 1 || counts.tabMinusOne !== counts.total - 1) {
         results.failures.push(
            FormatString.formatString(AccessibilityStrings.accessibility.messages.rovingTabindex, {
               context,
               selector: itemSelector,
               total: counts.total,
               tabZero: counts.tabZero,
               tabMinusOne: counts.tabMinusOne,
            })
         );
      }
   }
}
