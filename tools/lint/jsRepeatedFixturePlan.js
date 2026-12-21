import { JsFixtureConstantName } from './jsFixtureConstantName.js';
import { JsFixtureLiteralCollector } from './jsFixtureLiteralCollector.js';
import { JsFixtureLiteralKind } from './jsFixtureLiteralKind.js';

export class JsRepeatedFixturePlan {
   static repeatedFixturePlan(program) {
      const grouped = new Map();

      JsFixtureLiteralCollector.collectFixtureLiterals(program).forEach(literal => {
         const entries = grouped.get(literal.value) ?? [];
         entries.push(literal);
         grouped.set(literal.value, entries);
      });

      const assignments = JsFixtureConstantName.simpleStringAssignments(program);
      const taken = JsFixtureConstantName.bindingNames(program);
      const plan = new Map();

      grouped.forEach((literals, value) => {
         if (literals.length < 2) {
            return;
         }

         const keeper = assignments.find(assignment => assignment.value === value) ?? null;
         const keeperIsShadowed = keeper && literals.some(literal => (
            literal.node !== keeper.init && JsFixtureConstantName.nameIsShadowed(keeper.name, literal)
         ));

         if (keeper && !keeperIsShadowed) {
            plan.set(value, {
               name: keeper.name,
               keeper,
               literals,
            });
            return;
         }

         plan.set(value, {
            name: JsFixtureConstantName.constantName(JsFixtureLiteralKind.fixtureLiteralKind(value), value, taken),
            keeper: null,
            literals,
         });
      });

      return plan;
   }

   static firstDefinitionStart(program) {
      const statement = program.body.find(item => (
         item.type === 'FunctionDeclaration'
         || item.type === 'ClassDeclaration'
         || item.type === 'ExpressionStatement'
      ));

      return statement?.range[0] ?? null;
   }

   static executesAtImport(literal) {
      return !literal.ancestors.some(ancestor => (
         ancestor.type === 'FunctionDeclaration'
         || ancestor.type === 'FunctionExpression'
         || ancestor.type === 'ArrowFunctionExpression'
      ));
   }

   static keeperMustMove(keeper, literals, program) {
      const firstDefinition = this.firstDefinitionStart(program);

      return literals.some(literal => (
         literal.node !== keeper.init
         && literal.node.range[0] < keeper.statement.range[0]
         && this.executesAtImport(literal)
      )) || (
         firstDefinition != null
         && keeper.statement.range[0] >= firstDefinition
      );
   }
}
