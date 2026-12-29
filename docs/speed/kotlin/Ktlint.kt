package bench

import com.intellij.lang.ASTNode
import io.github.ktlint.core.cli.ruleset.core.api.RuleSetV2Provider
import io.github.ktlint.core.rule.engine.core.api.RuleId
import io.github.ktlint.core.rule.engine.core.api.RuleSetId
import io.github.ktlint.core.rule.engine.core.api.RuleV2
import io.github.ktlint.core.rule.engine.core.api.RuleV2Provider

/** Goes through the nodes itself and skips leaves. That is faster than letting ktlint do it. */
class KtlintChecks : RuleV2(RuleId("bench:checks"), About(), emptySet()) {
    override fun beforeVisitChildNodes(node: ASTNode) {
        object : Checks() {
            override fun report(check: String, at: ASTNode) = emit(at.startOffset, check)
        }.walk(node)
        stopTraversalOfAST()
    }
}

class KtlintProvider : RuleSetV2Provider(RuleSetId("bench")) {
    override fun getRuleProviders() = setOf(RuleV2Provider { KtlintChecks() })
}
