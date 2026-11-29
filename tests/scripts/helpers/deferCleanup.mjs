export function deferCleanup(cleanup) {
   return { [Symbol.dispose]: cleanup };
}
