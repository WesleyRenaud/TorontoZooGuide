export default [
   {
      ignores: [
         '.git/**',
         '.vscode/**',
         '__pycache__/**',
         'images/**',
         'node_modules/**'
      ]
   },
   {
      files: [ 'scripts/**/*.js', 'tools/lint/**/*.js', 'tools/accessibility/**/*.js' ],
      languageOptions: {
         ecmaVersion: 'latest',
         sourceType: 'module'
      },
      rules: {
         'array-bracket-spacing': [ 'error', 'never' ],
         'computed-property-spacing': [ 'error', 'never' ],
         'space-in-parens': [ 'error', 'never' ],
         'no-unused-vars': [ 'error', { args: 'all', argsIgnorePattern: '^_', caughtErrors: 'none', ignoreRestSiblings: true } ],
         'no-trailing-spaces': [ 'error', { skipBlankLines: false, ignoreComments: false } ]
      }
   },
   {
      files: [ 'tests/**/*.{js,mjs,cjs}' ],
      rules: {
         'no-restricted-syntax': [
            'error',
            {
               selector: 'TryStatement',
               message: 'Test files must not use try blocks. Use assertions for expected errors and scoped cleanup for teardown.'
            },
            {
               selector: ':matches(Program, BlockStatement, StaticBlock, SwitchCase) > BlockStatement',
               message: 'Test files must not use standalone blocks.'
            }
         ]
      }
   }
];
