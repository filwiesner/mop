import SwiftLintCore
import SwiftSyntax

struct BenchRule: SourceKitFreeRule, OptInRule {
    var configuration = SeverityConfiguration<Self>(.warning)

    static let description = RuleDescription(
        identifier: "bench",
        name: "Bench",
        description: "Bench checks",
        kind: .lint
    )

    func validate(file: SwiftLintFile) -> [StyleViolation] {
        var found = [StyleViolation]()
        BenchChecks { check, token in
            found.append(StyleViolation(
                ruleDescription: Self.description,
                severity: configuration.severity,
                location: Location(file: file, position: token.positionAfterSkippingLeadingTrivia),
                reason: "\(check)"
            ))
        }.check(file.syntaxTree)
        return found
    }
}
