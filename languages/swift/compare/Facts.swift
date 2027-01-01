import Foundation
import SwiftOperators
import SwiftParser
import SwiftSyntax

/// Lists what the compiler's own parser sees in Swift code, one line for each, as `mop facts` does.
/// Usage: facts FOLDER. Every line has the path, place, kind and name, what it's in, and how a type is written.
final class Facts: SyntaxVisitor {
  let path: String
  let map: SourceLocationConverter
  /// Calls that are really patterns, such as the `.a(let b)` in `case .a(let b)`.
  var patterns: Set<SyntaxIdentifier> = []
  var out = ""

  init(_ path: String, _ tree: some SyntaxProtocol) {
    self.path = path
    map = SourceLocationConverter(fileName: path, tree: tree)
    super.init(viewMode: .sourceAccurate)
  }

  func place(_ n: some SyntaxProtocol) -> String {
    let l = map.location(for: n.positionAfterSkippingLeadingTrivia)
    return "\(l.line):\(l.column)"
  }

  func say(_ kind: String, _ name: String, _ at: some SyntaxProtocol, of n: some SyntaxProtocol, written: String = "") {
    say(kind, name, at, in: ["lambda", "catch"].contains(kind) ? "" : owner(of: Syntax(n)), written: written)
  }
  func say(_ kind: String, _ name: String, _ at: some SyntaxProtocol, in owner: String, written: String = "") {
    let name = name.replacing("`", with: "").filter { !$0.isWhitespace }
    out += "\(path)\t\(place(at))\t\(kind)\t\(name)\t\(owner)\t\(written.split(whereSeparator: \.isWhitespace).joined(separator: " "))\n"
  }

  /// Where the declaration or call that some code is in starts.
  func owner(of n: Syntax) -> String {
    var child = n
    while let p = child.parent {
      if let c = p.as(FunctionCallExprSyntax.self), !patterns.contains(c.id), child.id != c.calledExpression.id, let name = callee(c) { return place(name) }
      if let m = p.as(MacroExpansionExprSyntax.self) { return place(m.macroName) }
      if let m = p.as(MacroExpansionDeclSyntax.self) { return place(m.macroName) }
      if let d = p.as(FunctionDeclSyntax.self) { return place(d.name) }
      if let d = p.as(InitializerDeclSyntax.self) { return place(d.initKeyword) }
      if let d = p.as(DeinitializerDeclSyntax.self) { return place(d.deinitKeyword) }
      if let d = p.as(FunctionParameterSyntax.self), p.parent?.parent?.parent?.parent?.is(FunctionDeclSyntax.self) == true || p.parent?.parent?.parent?.parent?.is(InitializerDeclSyntax.self) == true { return place(d.secondName ?? d.firstName) }
      if let d = p.as(EnumCaseElementSyntax.self) { return place(d.name) }
      if let d = p.as(PatternBindingSyntax.self) { return place(d.pattern) }
      if let d = p.as(OptionalBindingConditionSyntax.self) { return place(d.pattern) }
      if let d = p.as(ExtensionDeclSyntax.self) { return place(d.extendedType) }
      if let d = p.asProtocol(NamedDeclSyntax.self), p.asProtocol(DeclGroupSyntax.self) != nil { return place(d.name) }
      child = p
    }
    return ""
  }

  // Declarations

  /// Says which attributes a declaration has. They're where the declaration is, because mop only knows their names.
  func attributes(_ list: AttributeListSyntax, _ at: some SyntaxProtocol, of n: some SyntaxProtocol) {
    for a in list {
      if let a = a.as(AttributeSyntax.self) { say("annotation", bareName(a.attributeName), at, of: n) }
    }
  }
  /// A type's name without type arguments, as in `A.C` for `A<B>.C`.
  func bareName(_ t: TypeSyntax) -> String {
    if let m = t.as(MemberTypeSyntax.self) { return bareName(m.baseType) + "." + m.name.text }
    return t.as(IdentifierTypeSyntax.self)?.name.text ?? t.trimmedDescription
  }
  func declared(_ kind: String, _ name: TokenSyntax, _ n: some SyntaxProtocol) -> SyntaxVisitorContinueKind {
    say(kind, name.text, name, of: n)
    if let d = n.asProtocol(WithAttributesSyntax.self) { attributes(d.attributes, name, of: n) }
    return .visitChildren
  }
  func parameters(_ list: FunctionParameterListSyntax) {
    for p in list {
      let name = p.secondName ?? p.firstName
      say("parameter", name.text, name, of: p)
      attributes(p.attributes, name, of: p)
      type("type", p.type, of: p.type)
    }
  }
  /// A type as it's written, without `@escaping` and the like.
  func type(_ kind: String, _ t: TypeSyntax, of n: some SyntaxProtocol) {
    let bare = t.as(AttributedTypeSyntax.self)?.baseType ?? t
    say(kind, "", bare, of: n, written: bare.trimmedDescription)
  }
  func type(_ kind: String, _ t: TypeSyntax, in owner: String) {
    let bare = t.as(AttributedTypeSyntax.self)?.baseType ?? t
    say(kind, "", bare, in: owner, written: bare.trimmedDescription)
  }
  /// A parameter of a closure or accessor. `$a` is about `a`.
  func taken(_ name: TokenSyntax, by n: some SyntaxProtocol) {
    say("parameter", bound(name), name, in: place(n))
  }
  func bound(_ name: TokenSyntax) -> String {
    name.text.count > 1 && name.text.hasPrefix("$") ? String(name.text.dropFirst()) : name.text
  }
  /// Everything that's extended, where `A & B` is two. The attributes in front of a type go for all of it.
  func supertypes(_ n: some DeclGroupSyntax) {
    var known: Set<String> = []
    func add(_ t: TypeSyntax, _ attributes: [String]) {
      if let a = t.as(AttributedTypeSyntax.self) {
        add(a.baseType, attributes + a.attributes.compactMap { $0.as(AttributeSyntax.self).map { bareName($0.attributeName) } })
      } else if let c = t.as(CompositionTypeSyntax.self) {
        c.elements.forEach { add($0.type, attributes) }
      } else if let p = t.as(TupleTypeSyntax.self), p.elements.count == 1, let one = p.elements.first?.type, one.is(CompositionTypeSyntax.self) {
        add(one, attributes)
      } else {
        // `B<C>` twice is also one.
        let name = t.as(IdentifierTypeSyntax.self)?.name.text ?? t.trimmedDescription
        guard known.insert(name).inserted else { return }
        say("supertype", "", t, of: Syntax(n.memberBlock), written: t.trimmedDescription)
        for a in attributes { say("annotation", a, t, of: Syntax(n.memberBlock)) }
      }
    }
    n.inheritanceClause?.inheritedTypes.forEach { add($0.type, []) }
    guard n.is(ProtocolDeclSyntax.self) else { return }
    for r in n.genericWhereClause?.requirements ?? [] {
      if case .conformanceRequirement(let c) = r.requirement, c.leftType.trimmedDescription == "Self" { add(c.rightType, []) }
    }
  }
  func group(_ kind: String, _ name: TokenSyntax, _ n: some DeclGroupSyntax) -> SyntaxVisitorContinueKind {
    supertypes(n)
    return declared(kind, name, n)
  }
  override func visit(_ n: ClassDeclSyntax) -> SyntaxVisitorContinueKind { group("class", n.name, n) }
  override func visit(_ n: StructDeclSyntax) -> SyntaxVisitorContinueKind { group("struct", n.name, n) }
  override func visit(_ n: EnumDeclSyntax) -> SyntaxVisitorContinueKind { group("enum", n.name, n) }
  override func visit(_ n: ActorDeclSyntax) -> SyntaxVisitorContinueKind { group("actor", n.name, n) }
  override func visit(_ n: ProtocolDeclSyntax) -> SyntaxVisitorContinueKind { group("protocol", n.name, n) }
  override func visit(_ n: EnumCaseElementSyntax) -> SyntaxVisitorContinueKind {
    if let d = n.parent?.parent?.as(EnumCaseDeclSyntax.self) { attributes(d.attributes, n.name, of: n) }
    return declared("enum-entry", n.name, n)
  }
  override func visit(_ n: ExtensionDeclSyntax) -> SyntaxVisitorContinueKind {
    supertypes(n)
    say("extension", "", n.extendedType, of: n)
    attributes(n.attributes, n.extendedType, of: n)
    return .visitChildren
  }
  override func visit(_ n: FunctionDeclSyntax) -> SyntaxVisitorContinueKind {
    parameters(n.signature.parameterClause.parameters)
    if let r = n.signature.returnClause { type("result", r.type, of: r) }
    return declared("function", n.name, n)
  }
  override func visit(_ n: InitializerDeclSyntax) -> SyntaxVisitorContinueKind {
    parameters(n.signature.parameterClause.parameters)
    return declared("init", n.initKeyword, n)
  }
  override func visit(_ n: DeinitializerDeclSyntax) -> SyntaxVisitorContinueKind { declared("deinit", n.deinitKeyword, n) }
  override func visit(_ n: PatternBindingSyntax) -> SyntaxVisitorContinueKind {
    say("property", n.pattern.trimmedDescription, n.pattern, of: n)
    if let d = n.parent?.parent?.as(VariableDeclSyntax.self) { attributes(d.attributes, n.pattern, of: n) }
    if let t = n.typeAnnotation { type("type", t.type, of: t) }
    if let b = n.accessorBlock {
      switch b.accessors {
      case .getter: say("accessor", "get", b, of: b)
      case .accessors(let all):
        for a in all {
          say("accessor", a.accessorSpecifier.text, a.accessorSpecifier, of: a)
          if let p = a.parameters { taken(p.name, by: a.accessorSpecifier) }
          attributes(a.attributes, a.accessorSpecifier, of: a)
        }
      @unknown default: break
      }
    }
    return .visitChildren
  }
  override func visit(_ n: OptionalBindingConditionSyntax) -> SyntaxVisitorContinueKind {
    say("property", n.pattern.trimmedDescription, n.pattern, of: n)
    if let t = n.typeAnnotation { type("type", t.type, of: t) }
    if n.initializer == nil, let p = n.pattern.as(IdentifierPatternSyntax.self) { say("reference", p.identifier.text, p, of: n.pattern) }
    return .visitChildren
  }
  // Rules only see the names of these, which `attributes` says.
  override func visit(_ n: AttributeSyntax) -> SyntaxVisitorContinueKind { .skipChildren }
  override func visit(_ n: IfConfigClauseSyntax) -> SyntaxVisitorContinueKind {
    if let e = n.elements { walk(e) }
    return .skipChildren
  }

  // Calls and names

  /// The name that's called, if it is one.
  func callee(_ n: FunctionCallExprSyntax) -> TokenSyntax? {
    var c = n.calledExpression
    while true {
      if let g = c.as(GenericSpecializationExprSyntax.self) { c = g.expression } else if let o = c.as(OptionalChainingExprSyntax.self) { c = o.expression } else { break }
    }
    let name = c.as(DeclReferenceExprSyntax.self)?.baseName ?? c.as(MemberAccessExprSyntax.self)?.declName.baseName
    return name.flatMap { isNumber($0) ? nil : $0 }
  }
  override func visit(_ n: FunctionCallExprSyntax) -> SyntaxVisitorContinueKind {
    guard !patterns.contains(n.id), let name = callee(n) else { return .visitChildren }
    for a in n.arguments { say("argument", a.label?.text ?? "", a, of: a) }
    return declared("call", name, n)
  }
  func isNumber(_ t: TokenSyntax) -> Bool {
    if case .integerLiteral = t.tokenKind { return true }
    return false
  }
  /// Whether an expression is only names, as in `a?.b.c`.
  func isPath(_ e: ExprSyntax) -> Bool {
    if let o = e.as(OptionalChainingExprSyntax.self) { return isPath(o.expression) }
    if let g = e.as(GenericSpecializationExprSyntax.self) { return isPath(g.expression) }
    if let m = e.as(MemberAccessExprSyntax.self) {
      return !isNumber(m.declName.baseName) && (m.base.map(isPath) ?? true)
    }
    return e.is(DeclReferenceExprSyntax.self)
  }
  /// Whether `[A]` is a type, as in `[A].self` and `[A]()`.
  func isType(_ e: some ExprSyntaxProtocol) -> Bool {
    if let m = e.parent?.as(MemberAccessExprSyntax.self) { return ["self", "init"].contains(m.declName.baseName.text) }
    return e.parent?.as(FunctionCallExprSyntax.self)?.calledExpression.id == e.id
  }
  override func visit(_ n: ArrayExprSyntax) -> SyntaxVisitorContinueKind { isType(n) ? .skipChildren : .visitChildren }
  override func visit(_ n: DictionaryExprSyntax) -> SyntaxVisitorContinueKind { isType(n) ? .skipChildren : .visitChildren }
  override func visit(_ n: KeyPathExprSyntax) -> SyntaxVisitorContinueKind {
    // In `\.a.b`, both names are references.
    for c in n.components {
      if let p = c.component.as(KeyPathPropertyComponentSyntax.self), !isNumber(p.declName.baseName) { say("reference", p.declName.baseName.text, p, of: p) }
    }
    return .visitChildren
  }
  override func visit(_ n: ClosureCaptureSyntax) -> SyntaxVisitorContinueKind {
    if n.initializer == nil { say("reference", n.name.text, n.name, of: n) }
    return .visitChildren
  }
  override func visit(_ n: DeclReferenceExprSyntax) -> SyntaxVisitorContinueKind {
    if isNumber(n.baseName) { return .visitChildren }
    if case .binaryOperator = n.baseName.tokenKind { return .visitChildren }
    var whole = ExprSyntax(n)
    if let m = n.parent?.as(MemberAccessExprSyntax.self), m.declName.id == n.id { whole = ExprSyntax(m) }
    if n.parent?.is(KeyPathPropertyComponentSyntax.self) == true || n.parent?.is(MacroExpansionExprSyntax.self) == true || n.parent?.is(PlatformVersionSyntax.self) == true { return .visitChildren }
    var up = whole
    while let p = up.parent {
      if let o = p.as(OptionalChainingExprSyntax.self) { up = ExprSyntax(o) } else if let g = p.as(GenericSpecializationExprSyntax.self), g.expression.id == up.id { up = ExprSyntax(g) } else { break }
    }
    if let c = up.parent?.as(FunctionCallExprSyntax.self), c.calledExpression.id == up.id { return .visitChildren }
    if let m = up.parent?.as(MemberAccessExprSyntax.self), m.base?.id == up.id, isPath(up) {
      // A longer path has it, unless that's called or ends in a number.
      if !isNumber(m.declName.baseName) {
        var call = ExprSyntax(m)
        while let p = call.parent {
          if let o = p.as(OptionalChainingExprSyntax.self) { call = ExprSyntax(o) } else if let g = p.as(GenericSpecializationExprSyntax.self), g.expression.id == call.id { call = ExprSyntax(g) } else { break }
        }
        let isCalled = call.parent?.as(FunctionCallExprSyntax.self).map { $0.calledExpression.id == call.id } ?? false
        if !isCalled || (call.parent.map { patterns.contains($0.id) } ?? false) { return .visitChildren }
      }
    }
    if isPattern(whole) { return .visitChildren }
    say("reference", n.baseName.text, n.baseName, of: n)
    return .visitChildren
  }
  override func visit(_ n: MacroExpansionExprSyntax) -> SyntaxVisitorContinueKind { declared("macro", n.macroName, n) }
  override func visit(_ n: MacroExpansionDeclSyntax) -> SyntaxVisitorContinueKind { declared("macro", n.macroName, n) }
  override func visit(_ n: ClosureExprSyntax) -> SyntaxVisitorContinueKind {
    say("lambda", "", n, of: n)
    switch n.signature?.parameterClause {
    case .simpleInput(let all): for p in all { taken(p.name, by: n) }
    case .parameterClause(let c):
      for p in c.parameters {
        let name = p.secondName ?? p.firstName
        taken(name, by: n)
        if let t = p.type { type("type", t, in: place(name)) }
      }
    default: break
    }
    return .visitChildren
  }

  // Operators

  func operation(_ name: String, _ n: some SyntaxProtocol) -> SyntaxVisitorContinueKind {
    // `((A) -> B).self`
    if name == "->" { return .visitChildren }
    let isAssignment = name == "=" || (name.hasSuffix("=") && (name.count == 3 || "+-*/%&|^".contains(name.first!)) && !["==", "!=", "<=", ">=", "===", "!==", "~="].contains(name))
    if isAssignment { say("assignment", "", n, of: n) } else { say("operation", name, n, of: n) }
    return .visitChildren
  }
  override func visit(_ n: InfixOperatorExprSyntax) -> SyntaxVisitorContinueKind {
    operation(n.operator.is(AssignmentExprSyntax.self) ? "=" : n.operator.trimmedDescription, n)
  }
  override func visit(_ n: PrefixOperatorExprSyntax) -> SyntaxVisitorContinueKind {
    let isNumber = ["-", "+"].contains(n.operator.text) && (n.expression.is(IntegerLiteralExprSyntax.self) || n.expression.is(FloatLiteralExprSyntax.self))
    return isNumber ? .visitChildren : operation(n.operator.text, n)
  }
  override func visit(_ n: PostfixOperatorExprSyntax) -> SyntaxVisitorContinueKind { operation(n.operator.text, n) }
  override func visit(_ n: ForceUnwrapExprSyntax) -> SyntaxVisitorContinueKind { operation("!", n) }
  override func visit(_ n: IsExprSyntax) -> SyntaxVisitorContinueKind { operation("is", n) }
  override func visit(_ n: AsExprSyntax) -> SyntaxVisitorContinueKind { patterns.contains(n.id) ? .visitChildren : operation("as" + (n.questionOrExclamationMark?.text ?? ""), n) }
  override func visit(_ n: TernaryExprSyntax) -> SyntaxVisitorContinueKind {
    say("ternary", "", n, of: n)
    return .visitChildren
  }

  // Statements

  func statement(_ kind: String, _ n: some SyntaxProtocol) -> SyntaxVisitorContinueKind {
    say(kind, "", n, of: n)
    return .visitChildren
  }
  override func visit(_ n: IfExprSyntax) -> SyntaxVisitorContinueKind {
    // An `else if` belongs to the first one.
    n.parent?.is(IfExprSyntax.self) == true ? .visitChildren : statement("if", n)
  }
  override func visit(_ n: GuardStmtSyntax) -> SyntaxVisitorContinueKind { statement("guard", n) }
  override func visit(_ n: SwitchExprSyntax) -> SyntaxVisitorContinueKind { statement("switch", n) }
  override func visit(_ n: ReturnStmtSyntax) -> SyntaxVisitorContinueKind { statement("return", n) }
  override func visit(_ n: ThrowStmtSyntax) -> SyntaxVisitorContinueKind { statement("throw", n) }
  override func visit(_ n: BreakStmtSyntax) -> SyntaxVisitorContinueKind { statement("break", n) }
  override func visit(_ n: ContinueStmtSyntax) -> SyntaxVisitorContinueKind { statement("continue", n) }
  override func visit(_ n: WhileStmtSyntax) -> SyntaxVisitorContinueKind { statement("loop", n) }
  override func visit(_ n: RepeatStmtSyntax) -> SyntaxVisitorContinueKind { statement("loop", n) }
  override func visit(_ n: DoStmtSyntax) -> SyntaxVisitorContinueKind { statement("do", n) }
  override func visit(_ n: CatchClauseSyntax) -> SyntaxVisitorContinueKind { statement("catch", n) }
  override func visit(_ n: DeferStmtSyntax) -> SyntaxVisitorContinueKind { statement("defer", n) }
  override func visit(_ n: TryExprSyntax) -> SyntaxVisitorContinueKind { statement("try", n) }
  override func visit(_ n: AwaitExprSyntax) -> SyntaxVisitorContinueKind { statement("await", n) }
  override func visit(_ n: ForStmtSyntax) -> SyntaxVisitorContinueKind {
    if let t = n.tryKeyword { say("try", "", t, of: n) }
    if let t = n.awaitKeyword { say("await", "", t, of: n) }
    mark(n.pattern, binds: n.caseKeyword == nil)
    return statement("loop", n)
  }

  // Patterns

  /// With `binds`, names in it are new, as in `let (a, b)`.
  func mark(_ p: PatternSyntax, binds: Bool = false) {
    if let e = p.as(ExpressionPatternSyntax.self) { mark(e.expression, binds: binds) }
    if let v = p.as(ValueBindingPatternSyntax.self) { mark(v.pattern, binds: true) }
    if let t = p.as(TuplePatternSyntax.self) { t.elements.forEach { mark($0.pattern, binds: binds) } }
    if binds, let i = p.as(IdentifierPatternSyntax.self) { say("property", bound(i.identifier), i, of: i) }
    if binds, p.is(WildcardPatternSyntax.self) { say("property", "_", p, of: p) }
  }
  func mark(_ e: ExprSyntax, binds: Bool = false) {
    if let c = e.as(FunctionCallExprSyntax.self), c.trailingClosure == nil, c.calledExpression.is(MemberAccessExprSyntax.self) {
      patterns.insert(c.id)
      c.arguments.forEach { mark($0.expression, binds: binds) }
    } else if let t = e.as(TupleExprSyntax.self) {
      t.elements.forEach { mark($0.expression, binds: binds) }
    } else if let o = e.as(OptionalChainingExprSyntax.self) {
      mark(o.expression, binds: binds)
    } else if let a = e.as(AsExprSyntax.self) {
      patterns.insert(a.id)
      mark(a.expression, binds: binds)
    } else if let p = e.as(PatternExprSyntax.self) {
      mark(p.pattern, binds: binds)
    } else if binds, e.is(DiscardAssignmentExprSyntax.self) {
      say("property", "_", e, of: e)
    } else if e.is(MemberAccessExprSyntax.self) || e.is(DeclReferenceExprSyntax.self) {
      patterns.insert(e.id)
    }
  }
  /// `.a` in a pattern is a case, not a use of something. `A.b` is both.
  func isPattern(_ e: ExprSyntax) -> Bool {
    patterns.contains(e.id) && e.as(MemberAccessExprSyntax.self).map { $0.base == nil } ?? false
  }
  override func visit(_ n: SwitchCaseItemSyntax) -> SyntaxVisitorContinueKind { mark(n.pattern); return .visitChildren }
  override func visit(_ n: MatchingPatternConditionSyntax) -> SyntaxVisitorContinueKind { mark(n.pattern); return .visitChildren }
  override func visit(_ n: CatchItemSyntax) -> SyntaxVisitorContinueKind {
    if let p = n.pattern { mark(p) }
    return .visitChildren
  }
}

/// Swift's operators, and the ones in this file that Swift doesn't have, which bind as they do by default.
func operators(in tree: SourceFileSyntax) -> OperatorTable {
  var table = OperatorTable.standardOperators
  for t in tree.tokens(viewMode: .sourceAccurate) {
    if case .binaryOperator(let name) = t.tokenKind, table.infixOperator(named: name) == nil {
      table.addSourceFile(Parser.parse(source: "infix operator \(name): DefaultPrecedence")) { _ in }
    }
  }
  return table
}

let root = CommandLine.arguments[1]
var files: [String] = []
while let line = readLine() { files.append(line) }
let lock = NSLock()
DispatchQueue.concurrentPerform(iterations: files.count) { i in
  autoreleasepool {
    guard let d = FileManager.default.contents(atPath: root + "/" + files[i]), let s = String(data: d, encoding: .utf8) else { return }
    let tree = Parser.parse(source: s)
    var v: Facts
    if tree.hasError {
      v = Facts(files[i], tree)
      v.out = "\(files[i])\t1:1\tnot-fully-checked\n"
    } else {
      let folded = operators(in: tree).foldAll(tree) { _ in }
      v = Facts(files[i], folded)
      v.walk(folded)
    }
    lock.lock()
    FileHandle.standardOutput.write(v.out.data(using: .utf8)!)
    lock.unlock()
  }
}
