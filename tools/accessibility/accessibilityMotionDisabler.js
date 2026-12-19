export class AccessibilityMotionDisabler {
   static DISABLED_MOTION_CSS = '*, *::before, *::after { transition: none !important; animation: none !important; }';

   static async disableMotion(context) {
      await context.addInitScript(css => {
         const appendStyle = () => {
            const style = document.createElement('style');

            style.textContent = css;
            document.documentElement.appendChild(style);
         };

         if (document.documentElement) {
            appendStyle();
            return;
         }

         document.addEventListener('readystatechange', appendStyle, { once: true });
      }, AccessibilityMotionDisabler.DISABLED_MOTION_CSS);
   }
}
