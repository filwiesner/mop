import SwiftSyntax

/// All 13 checks in one visitor, looking at each node once.
final class BenchChecks: SyntaxVisitor {
    private let report: (StaticString, TokenSyntax) -> Void
    private var testClasses: [TokenSyntax] = []

    init(report: @escaping (StaticString, TokenSyntax) -> Void) {
        self.report = report
        super.init(viewMode: .sourceAccurate)
    }

    func check(_ file: SourceFileSyntax) {
        topLevel(file.statements)
        if testClasses.count > 1 { for keyword in testClasses { report("single-test-class", keyword) } }
        walk(file)
    }

    private func topLevel(_ items: CodeBlockItemListSyntax) {
        for item in items {
            guard case .decl(let decl) = item.item else { continue }
            if let conditional = decl.as(IfConfigDeclSyntax.self) {
                for clause in conditional.clauses { if case .statements(let inner) = clause.elements { topLevel(inner) } }
                continue
            }
            if let type = decl.as(ClassDeclSyntax.self), let parents = type.inheritanceClause?.inheritedTypes,
               parents.contains(where: { named($0.type, "XCTestCase", "QuickSpec") }) {
                testClasses.append(type.classKeyword)
            }
            if !decl.is(ExtensionDeclSyntax.self), let modifiers = decl.asProtocol((any WithModifiersSyntax).self)?.modifiers,
               let found = modifiers.first(where: { $0.name.tokenKind == .keyword(.fileprivate) && $0.detail == nil }) {
                report("private-over-fileprivate", found.name)
            }
        }
    }

    private func named(_ type: TypeSyntax, _ names: String...) -> Bool {
        guard let name = type.as(IdentifierTypeSyntax.self)?.name.text else { return false }
        return names.contains(name)
    }

    override func visit(_ node: AsExprSyntax) -> SyntaxVisitorContinueKind {
        if node.questionOrExclamationMark?.tokenKind == .exclamationMark { report("force-cast", node.asKeyword) }
        return .visitChildren
    }

    override func visit(_ node: UnresolvedAsExprSyntax) -> SyntaxVisitorContinueKind {
        if node.questionOrExclamationMark?.tokenKind == .exclamationMark { report("force-cast", node.asKeyword) }
        return .visitChildren
    }

    override func visit(_ node: TryExprSyntax) -> SyntaxVisitorContinueKind {
        if node.questionOrExclamationMark?.tokenKind == .exclamationMark { report("force-try", node.tryKeyword) }
        return .visitChildren
    }

    // mop looks at the types of a typealias, but not at those of an associatedtype. mop 0.2.1, which the published times
    // are from, looked at neither, so a TypeAliasDeclSyntax was skipped here too.
    override func visit(_: AssociatedTypeDeclSyntax) -> SyntaxVisitorContinueKind { .skipChildren }

    override func visit(_ node: TupleTypeSyntax) -> SyntaxVisitorContinueKind {
        if node.elements.count > 4 { report("large-tuple", node.leftParen) }
        return .visitChildren
    }

    override func visit(_ node: FunctionCallExprSyntax) -> SyntaxVisitorContinueKind {
        if let called = node.calledExpression.as(DeclReferenceExprSyntax.self) {
            switch called.baseName.text {
            case "fatalError": if noText(node) { report("fatal-error-message", called.baseName) }
            case "XCTFail": if noText(node) { report("fail-message", called.baseName) }
            case "arc4random", "arc4random_uniform", "drand48": report("legacy-random", called.baseName)
            case "CGRectMake", "CGPointMake", "CGSizeMake", "CGVectorMake", "NSMakePoint", "NSMakeSize", "NSMakeRect",
                "NSMakeRange", "UIEdgeInsetsMake", "NSEdgeInsetsMake", "UIOffsetMake":
                report("legacy-constructor", called.baseName)
            case "Bundle", "NSError", "UIDevice":
                if node.arguments.isEmpty && node.trailingClosure == nil { report("direct-init", called.baseName) }
            default: break
            }
        } else if let member = node.calledExpression.as(MemberAccessExprSyntax.self),
                  member.declName.baseName.tokenKind == .keyword(.`init`), let base = member.base, isType(base) {
            report("explicit-init", member.declName.baseName)
        }
        return .visitChildren
    }

    private func noText(_ call: FunctionCallExprSyntax) -> Bool {
        guard let first = call.arguments.first else { return true }
        return call.arguments.count == 1 && first.expression.as(StringLiteralExprSyntax.self)?.isEmpty == true
    }

    private func isType(_ base: ExprSyntax) -> Bool {
        if let name = base.as(DeclReferenceExprSyntax.self) { return capital(name.baseName) }
        if let member = base.as(MemberAccessExprSyntax.self) {
            return capital(member.declName.baseName) && member.base.map(isType) == true
        }
        if let generic = base.as(GenericSpecializationExprSyntax.self) { return isType(generic.expression) }
        return false
    }

    private func capital(_ name: TokenSyntax) -> Bool { name.text.utf8.first.map { $0 >= 65 && $0 <= 90 } == true }

    override func visit(_ node: ProtocolDeclSyntax) -> SyntaxVisitorContinueKind {
        if node.name.text.hasSuffix("Delegate"), node.inheritanceClause == nil, node.genericWhereClause == nil,
           !node.attributes.contains(where: { $0.as(AttributeSyntax.self)?.attributeName.trimmedDescription == "objc" }) {
            report("delegate-protocol", node.protocolKeyword)
        }
        return .visitChildren
    }

    override func visit(_ node: VariableDeclSyntax) -> SyntaxVisitorContinueKind {
        guard node.bindings.count == 1, let binding = node.bindings.first,
              let name = binding.pattern.as(IdentifierPatternSyntax.self)?.identifier.text,
              name.hasSuffix("elegate"), name.hasSuffix("Delegate") || name.hasSuffix("delegate"),
              let member = node.parent?.as(MemberBlockItemSyntax.self),
              member.parent?.parent?.parent?.is(ClassDeclSyntax.self) == true,
              !node.modifiers.contains(where: { $0.name.tokenKind == .keyword(.weak) || $0.name.tokenKind == .keyword(.unowned) }) else { return .visitChildren }
        report("weak-delegate", node.bindingSpecifier)
        return .visitChildren
    }
}

private extension StringLiteralExprSyntax {
    var isEmpty: Bool {
        segments.allSatisfy { if case .stringSegment(let part) = $0 { return part.content.text.isEmpty } else { return false } }
    }
}
