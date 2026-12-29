import SwiftSyntax

/// Bench checks.
@_spi(Rules)
public final class Bench: SyntaxLintRule {
  public override func visit(_ node: SourceFileSyntax) -> SyntaxVisitorContinueKind {
    BenchChecks { self.diagnose(Finding.Message(stringLiteral: "\($0)"), on: $1) }.check(node)
    return .skipChildren
  }
}
