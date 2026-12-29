package bench

import com.intellij.lang.ASTNode
import io.gitlab.arturbosch.detekt.api.CodeSmell
import io.gitlab.arturbosch.detekt.api.Config
import io.gitlab.arturbosch.detekt.api.Debt
import io.gitlab.arturbosch.detekt.api.Entity
import io.gitlab.arturbosch.detekt.api.Issue
import io.gitlab.arturbosch.detekt.api.Location
import io.gitlab.arturbosch.detekt.api.Rule
import io.gitlab.arturbosch.detekt.api.RuleSet
import io.gitlab.arturbosch.detekt.api.RuleSetProvider
import io.gitlab.arturbosch.detekt.api.Severity
import org.jetbrains.kotlin.psi.KtFile

class DetektChecks(config: Config) : Rule(config) {
    override val issue = Issue("Checks", Severity.Style, "", Debt.FIVE_MINS)

    override fun visit(root: KtFile) {
        object : Checks() {
            // Entity.from would also make a signature, which takes time and is only for baselines.
            override fun report(check: String, at: ASTNode) =
                report(CodeSmell(issue, Entity("", "", Location.from(at.psi), null), check))
        }.walk(root.node)
    }
}

class DetektProvider : RuleSetProvider {
    override val ruleSetId = "bench"

    override fun instance(config: Config) = RuleSet(ruleSetId, listOf(DetektChecks(config)))
}
