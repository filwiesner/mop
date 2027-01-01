import java.nio.file.*;
import java.util.*;
import java.util.stream.*;
import org.jetbrains.kotlin.cli.jvm.compiler.*;
import org.jetbrains.kotlin.com.intellij.openapi.util.Disposer;
import org.jetbrains.kotlin.com.intellij.psi.*;
import org.jetbrains.kotlin.com.intellij.psi.impl.source.tree.LeafPsiElement;
import org.jetbrains.kotlin.com.intellij.psi.util.PsiTreeUtil;
import org.jetbrains.kotlin.config.CompilerConfiguration;
import org.jetbrains.kotlin.idea.KotlinFileType;
import org.jetbrains.kotlin.kdoc.psi.api.KDoc;
import org.jetbrains.kotlin.kdoc.psi.impl.KDocTag;
import org.jetbrains.kotlin.lexer.KtTokens;
import org.jetbrains.kotlin.psi.*;

/** Prints what `mop facts` should print for Kotlin files, using the compiler's own parser. */
public class Facts {
  static String src, path;
  static int[] starts;
  /** What the innermost loop's body is directly in. */
  static String looping;
  static StringBuilder out = new StringBuilder();

  /** Usage: Facts ROOT < paths relative to ROOT */
  public static void main(String[] args) throws Exception {
    var env = KotlinCoreEnvironment.createForProduction(
        Disposer.newDisposable(), new CompilerConfiguration(), EnvironmentConfigFiles.JVM_CONFIG_FILES);
    var files = PsiFileFactory.getInstance(env.getProject());
    var in = new Scanner(System.in);
    while (in.hasNextLine()) {
      path = in.nextLine();
      src = Files.readString(Path.of(args[0], path));
      if (src.contains("\r")) continue;
      starts = IntStream.concat(IntStream.of(0),
          IntStream.range(0, src.length()).filter(i -> src.charAt(i) == '\n').map(i -> i + 1)).toArray();
      var name = path.substring(path.lastIndexOf('/') + 1);
      var file = files.createFileFromText(name, KotlinFileType.INSTANCE, src);
      var error = PsiTreeUtil.findChildOfType(file, PsiErrorElement.class);
      if (error != null) line(at(error.getTextOffset()), "not-fully-checked");
      holders.clear();
      visit(file, null);
      comments(file);
    }
    System.out.print(out);
    System.exit(0);
  }

  /** A declaration or call, with where it starts and ends. */
  record Holder(String name, int from, int to) {}
  static List<Holder> holders = new ArrayList<>();

  static void hold(String name, PsiElement e, int from) {
    holders.add(new Holder(name, from, endOf(lastOf(e))));
  }

  /** The last thing in some code that isn't a comment, which the parser can put in the code before it. */
  static PsiElement lastOf(PsiElement e) {
    while (true) {
      var c = e.getLastChild();
      while (c instanceof PsiComment || c instanceof PsiWhiteSpace || c != null && c.getTextLength() == 0) c = c.getPrevSibling();
      if (c == null) return e;
      e = c;
    }
  }

  /** Comments, and what's documented by them. */
  static void comments(PsiElement file) {
    var documented = new HashSet<PsiElement>();
    for (var d : PsiTreeUtil.findChildrenOfType(file, KtDeclaration.class)) {
      var doc = d.getDocComment();
      if (doc == null) continue;
      documented.add(doc);
      var name = owners.get(d);
      if (name == null) continue;
      var pos = at(doc.getTextRange().getStartOffset());
      line(pos, "doc", "", detail("in", name), branches(d), "modifiers=/**");
      for (var t : PsiTreeUtil.findChildrenOfType(doc, KDocTag.class)) {
        // Some start a section, which has the same tag in it again.
        if (Arrays.stream(t.getChildren()).anyMatch(c -> c instanceof KDocTag && c.getTextOffset() == t.getTextOffset())) continue;
        if (t.getName() == null || t.getSubjectName() != null && t.getSubjectLink() == null) continue;
        var where = at(t.getTextRange().getStartOffset());
        line(where, "tag", t.getName(), detail("in", "doc @" + pos), branches(d));
        if (t.getSubjectName() != null) line(at(t.getSubjectLink().getTextRange().getStartOffset() + (t.getSubjectLink().getText().startsWith("[") ? 1 : 0)), "subject", t.getSubjectName(), detail("in", "tag " + t.getName() + "@" + where), branches(d));
      }
    }
    var all = new ArrayList<PsiComment>();
    collect(file, all);
    PsiElement last = null;
    for (var c : all) {
      if (documented.contains(c)) continue;
      int from = c.getTextRange().getStartOffset();
      var text = c.getText();
      if (last != null && text.startsWith("//") && last.getText().startsWith("//")) {
        var between = src.substring(endOf(last), from);
        var before = src.substring(src.lastIndexOf('\n', last.getTextRange().getStartOffset() - 1) + 1, last.getTextRange().getStartOffset());
        if (between.isBlank() && between.chars().filter(x -> x == '\n').count() == 1 && before.length() == between.length() - between.indexOf('\n') - 1 && (before.isBlank() || isGoing)) {
          last = c;
          isGoing = true;
          continue;
        }
      }
      isGoing = false;
      last = c;
      Holder around = null;
      for (var h : holders)
        if (h.from <= from && h.to >= endOf(c) && (around == null || h.to - h.from <= around.to - around.from)) around = h;
      line(at(from), "comment", "", detail("in", around == null ? null : around.name), branches(c),
          "modifiers=" + (text.startsWith("//") ? "//" : c instanceof KDoc ? "/**" : "/*"));
    }
  }

  static void collect(PsiElement e, List<PsiComment> all) {
    if (e instanceof PsiComment c) all.add(c);
    else for (var c = e.getFirstChild(); c != null; c = c.getNextSibling()) collect(c, all);
  }

  static boolean isGoing;
  /** What entities were called, for what documents them. */
  static Map<PsiElement, String> owners = new HashMap<>();

  static String at(int offset) {
    int i = Arrays.binarySearch(starts, offset);
    int line = i >= 0 ? i : -i - 2;
    // mop counts columns in bytes.
    return (line + 1) + ":" + (src.substring(starts[line], offset).getBytes(java.nio.charset.StandardCharsets.UTF_8).length + 1);
  }

  static void line(String... parts) {
    out.append(path);
    for (var p : parts) if (p != null) out.append('\t').append(p);
    out.append('\n');
  }

  static String detail(String label, String value) {
    return value == null || value.isEmpty() ? null : label + "=" + value;
  }

  static String details(String label, Collection<String> values) {
    return detail(label, values.stream().distinct().sorted().collect(Collectors.joining(",")));
  }

  /** The branches of `if` and `when` around something, with `!` on those that return or throw. */
  static String branches(PsiElement e) {
    var all = new ArrayList<String>();
    for (var c = e; c.getParent() != null; c = c.getParent()) {
      // The parser wraps the branches of an `if` in containers.
      var owner = c.getParent();
      KtExpression body = null;
      int index = -1;
      if (owner instanceof KtContainerNode box && box.getParent() instanceof KtIfExpression i) {
        if (i.getThen() == c) index = 0;
        else if (i.getElse() == c) index = 1;
        owner = i;
        body = index < 0 ? null : (KtExpression) c;
      } else if (owner instanceof KtWhenEntry w && w.getExpression() == c) {
        owner = w.getParent();
        index = ((KtWhenExpression) owner).getEntries().indexOf(w);
        body = (KtExpression) c;
      }
      if (body == null) continue;
      var leaves = body instanceof KtBlockExpression b ? b.getStatements().stream().anyMatch(Facts::leaves) : leaves(body);
      all.add(at(owner.getTextRange().getStartOffset()) + "/" + index + (leaves ? "!" : ""));
    }
    return details("branches", all);
  }

  static boolean leaves(KtExpression e) {
    return e instanceof KtReturnExpression || e instanceof KtThrowExpression;
  }

  static String oneLine(PsiElement e) {
    return e == null ? "" : String.join(" ", e.getText().trim().split("\\s+"));
  }

  static void visit(PsiElement e, String parent) {
    if (e instanceof KtImportDirective i && i.getImportedFqName() != null) {
      line(at(i.getImportedReference().getTextRange().getStartOffset()), "import", i.getImportedFqName().asString() + (i.isAllUnder() ? ".*" : ""));
      return;
    }
    if (e instanceof KtAnnotationEntry || e instanceof KtTypeReference || e instanceof KtPackageDirective
        || e instanceof KtFileAnnotationList) return;
    // In `(val a = name)`, the name is a property of what's taken apart, not code.
    if (e.getParent() instanceof KtDestructuringDeclarationEntry && e instanceof KtNameReferenceExpression) return;
    var inside = parent;
    if (e instanceof KtNamedFunction f && f.getNameIdentifier() != null) inside = function(f, parent);
    else if (e instanceof KtEnumEntry x && x.getNameIdentifier() != null) inside = simple("enum-entry", x, parent);
    else if (e instanceof KtClassOrObject c && (c.getNameIdentifier() != null || e instanceof KtObjectDeclaration o && o.isCompanion())) inside = type(c, parent);
    else if (e instanceof KtProperty p && p.getNameIdentifier() != null) inside = property(p, parent);
    else if (e instanceof KtParameter p && isEntity(p)) inside = parameter(p, parent);
    else if (e instanceof KtParameter p && p.getNameIdentifier() != null && takenBy(p) != null) bound("parameter", p, p.getTypeReference(), p.getAnnotationEntries(), List.of(), takenBy(p));
    else if (e instanceof KtParameter p && p.getNameIdentifier() != null && p.isLoopParameter()) bound("property", p, p.getTypeReference(), p.getAnnotationEntries(), List.of("local"), parent);
    else if (e instanceof KtDestructuringDeclarationEntry x && x.getNameIdentifier() != null) {
      var lambda = e.getParent().getParent() instanceof KtParameter p ? takenBy(p) : null;
      bound(lambda == null ? "property" : "parameter", x, x.getTypeReference(), x.getAnnotationEntries(), lambda != null ? List.of() : List.of(parent == null ? "top-level" : "local"), lambda == null ? parent : lambda);
    }
    else if ((e instanceof KtParameter || e instanceof KtContextReceiver) && e.getParent() instanceof KtContextReceiverList list && list.getParent().getParent() instanceof KtNamedFunction f && f.getNameIdentifier() != null) {
      var type = e instanceof KtParameter p ? p.getTypeReference() : ((KtContextReceiver) e).typeReference();
      var name = e instanceof KtParameter p ? p.getName() : "";
      var words = new ArrayList<String>();
      nullable(type, words);
      var pos = at(e.getTextRange().getStartOffset());
      line(pos, "context", name, detail("in", parent), branches(e), details("words", words));
      form("type", type, "context " + name + "@" + pos, e);
      return;
    }
    else if (e instanceof KtClassInitializer || e instanceof KtSecondaryConstructor) inside = initializer((KtDeclaration) e, parent);
    else if (e instanceof KtCallExpression c) inside = call(c, parent);
    else if (e instanceof KtCallableReferenceExpression r && r.getCallableReference() != null)
      line(at(r.getCallableReference().getTextOffset()), "reference", r.getCallableReference().getReferencedName(), detail("in", parent), branches(e), "words=callable");
    if (e instanceof KtNameReferenceExpression || e instanceof KtThisExpression) reference((KtExpression) e, parent);
    else if (e instanceof KtCatchClause c && c.getCatchParameter() != null) caught(c);
    flow(e, parent);
    if (inside != null && !inside.equals(parent)) {
      owners.put(e, inside);
      var pos = inside.substring(inside.lastIndexOf('@') + 1).split(":");
      var row = starts[Integer.parseInt(pos[0]) - 1];
      var from = row + new String(Arrays.copyOf(src.substring(row).getBytes(java.nio.charset.StandardCharsets.UTF_8), Integer.parseInt(pos[1]) - 1), java.nio.charset.StandardCharsets.UTF_8).length();
      hold(inside, e, from);
    }
    var outer = looping;
    if (e.getParent() instanceof KtContainerNodeForControlStructureBody box && box.getParent() instanceof KtLoopExpression
        || e instanceof KtContainerNodeForControlStructureBody && e.getParent() instanceof KtLoopExpression) looping = String.valueOf(parent);
    for (var c = e.getFirstChild(); c != null; c = c.getNextSibling()) visit(c, inside);
    looping = outer;
  }

  /** Branches, loops and their parts. Those don't change what the code in them is in. */
  static void flow(PsiElement e, String parent) {
    if (e instanceof KtTryExpression t) {
      var me = open("try", t, parent);
      code("body", t.getTryBlock(), me);
      if (t.getFinallyBlock() != null) code("finally", t.getFinallyBlock().getFinalExpression(), me);
    } else if (e instanceof KtIfExpression i && !isElseIf(i)) {
      var me = open("if", i, parent);
      while (true) {
        value("condition", i.getCondition(), me);
        if (i.getThen() != null) code("branch", i.getThen(), me);
        else if (i.getElseKeyword() == null) line(at(endOf(i)), "branch", "", detail("in", me));
        // `else if (a) { }.b()` is still a chain, although the parser has the call around the `if`.
        var next = i.getElse() == null ? null : firstIf(i.getElse());
        if (next == null) {
          if (i.getElse() != null) code("branch", i.getElse(), me, "else");
          break;
        }
        i = next;
      }
    } else if (e instanceof KtWhenExpression w) {
      var me = open("when", w, parent);
      if (w.getSubjectExpression() != null) value("subject", w.getSubjectVariable() != null ? w.getSubjectVariable() : w.getSubjectExpression(), me);
      for (var x : w.getEntries()) {
        for (var c : x.getConditions()) value("condition", c, me);
        if (x.getGuard() != null) value("condition", x.getGuard().getExpression(), me);
        if (x.getExpression() != null) {
          if (x.isElse()) code("branch", x.getExpression(), me, "else");
          else code("branch", x.getExpression(), me);
        }
      }
    } else if (e instanceof KtLoopExpression l) {
      var me = open("loop", l, parent);
      if (l instanceof KtForExpression f) value("subject", f.getLoopRange(), me);
      if (l instanceof KtWhileExpressionBase w) value("condition", w.getCondition(), me);
      if (l.getBody() != null) code("body", l.getBody(), me);
    } else if (e instanceof KtReturnExpression r) value("value", r.getReturnedExpression(), open("return", r, parent));
    else if (e instanceof KtThrowExpression t) value("value", t.getThrownExpression(), open("throw", t, parent));
    else if (e instanceof KtBreakExpression b) open("break", b, parent);
    else if (e instanceof KtContinueExpression c) open("continue", c, parent);
    else if (e instanceof KtBinaryExpression b && KtTokens.ALL_ASSIGNMENTS.contains(b.getOperationToken())) {
      var me = open("assignment", b, parent);
      value("target", b.getLeft(), me);
      value("value", b.getRight(), me);
    } else if (e instanceof KtUnaryExpression u && (u.getOperationToken() == KtTokens.PLUSPLUS || u.getOperationToken() == KtTokens.MINUSMINUS))
      value("target", u.getBaseExpression(), open("assignment", u, parent));
    else if (isOperation(e)) {
      var me = open("operation", (KtExpression) e, parent);
      if (e instanceof KtBinaryExpression b) {
        value("operand", b.getLeft(), me, "left");
        value("operand", b.getRight(), me, "right");
      } else if (e instanceof KtUnaryExpression u) value("operand", u.getBaseExpression(), me);
      else if (e instanceof KtBinaryExpressionWithTypeRHS a) {
        value("operand", a.getLeft(), me, "left");
        form("type", a.getRight(), me, a);
      } else if (e instanceof KtIsExpression i) {
        value("operand", i.getLeftHandSide(), me, "left");
        form("type", i.getTypeReference(), me, i);
      }
    }
  }

  /** Whether it has an operator. The sign of a number and assignments don't count. */
  static boolean isOperation(PsiElement e) {
    if (e instanceof KtBinaryExpression b) return !KtTokens.ALL_ASSIGNMENTS.contains(b.getOperationToken());
    if (e instanceof KtUnaryExpression u)
      return u.getOperationToken() != KtTokens.PLUSPLUS && u.getOperationToken() != KtTokens.MINUSMINUS
          && !(u.getBaseExpression() instanceof KtConstantExpression && (u.getOperationToken() == KtTokens.MINUS || u.getOperationToken() == KtTokens.PLUS));
    return e instanceof KtBinaryExpressionWithTypeRHS || e instanceof KtIsExpression;
  }

  static String sign(PsiElement e) {
    var sign = e instanceof KtOperationExpression o ? o.getOperationReference() : null;
    return sign == null ? "" : sign.getText();
  }

  static int endOf(PsiElement e) {
    return e.getTextRange().getEndOffset();
  }

  /** The `if` some code starts with. */
  static KtIfExpression firstIf(PsiElement e) {
    while (e != null && !(e instanceof KtIfExpression)) e = e instanceof KtBlockExpression || e instanceof KtLambdaExpression ? null : e.getFirstChild();
    return (KtIfExpression) e;
  }

  static boolean isElseIf(KtIfExpression i) {
    PsiElement top = i;
    while (top.getParent() != null && top.getParent().getFirstChild() == top && !(top.getParent() instanceof KtBlockExpression)
        && !(top instanceof KtContainerNode)) top = top.getParent();
    return top instanceof KtContainerNode && top.getParent() instanceof KtIfExpression outer && outer.getElse() != null && outer.getElse().getParent() == top;
  }

  static String open(String kind, KtExpression e, String parent) {
    var pos = at(e.getTextRange().getStartOffset());
    var name = e instanceof KtForExpression ? "for" : e instanceof KtDoWhileExpression ? "do" : e instanceof KtWhileExpression ? "while" : kind;
    var words = new ArrayList<String>();
    words.addAll(statement(e));
    if (e instanceof KtExpressionWithLabel l && l.getTargetLabel() != null) words.add("labelled");
    if (e instanceof KtWhenExpression w && w.getEntries().isEmpty()) words.add("empty");
    var values = new ArrayList<String>();
    if (e instanceof KtReturnExpression r) value(r.getReturnedExpression(), values);
    if (e instanceof KtThrowExpression t) value(t.getThrownExpression(), values);
    if (e instanceof KtBinaryExpression b) value(b.getRight(), values);
    if (e instanceof KtBinaryExpression b) name = lastName(b.getLeft());
    if (isOperation(e)) {
      name = sign(e);
      values.clear();
      if (name.equals("!!") && e instanceof KtPostfixExpression) words.add("forced");
      if (name.equals("as?")) words.add("optional");
    } else if (e instanceof KtUnaryExpression u) name = u.getBaseExpression() instanceof KtArrayAccessExpression ? "" : lastName(u.getBaseExpression());
    line(pos, kind, name, detail("in", parent), branches(e), details("words", words), details("evaluates-to", values));
    return kind + " " + name + "@" + pos;
  }

  /** The whole expression a call ends: `a.b()` for `b()`. */
  static PsiElement whole(PsiElement e) {
    while (e.getParent() instanceof KtQualifiedExpression q && q.getSelectorExpression() == e) e = q;
    return e;
  }

  /** With the annotation on the line before it. */
  static PsiElement annotated(PsiElement e) {
    if (e.getParent() instanceof KtAnnotatedExpression a && a.getBaseExpression() == e && a.getText().substring(0, e.getStartOffsetInParent()).contains("\n")) return a;
    return e;
  }

  static boolean isAlone(PsiElement e) {
    e = annotated(whole(e));
    if (e.getParent() instanceof KtBlockExpression b) return b.getStatements().size() == 1;
    return isBranch(e);
  }

  /** Whether it's a branch or body without braces. */
  static boolean isBranch(PsiElement e) {
    return e.getParent() instanceof KtContainerNodeForControlStructureBody || e.getParent() instanceof KtWhenEntry w && w.getExpression() == e;
  }

  /** Whether nothing uses what an expression gives. */
  static boolean isUnused(PsiElement e) {
    e = annotated(whole(e));
    var around = e.getParent();
    if (around instanceof KtScriptInitializer) return true;
    if (around instanceof KtBlockExpression b) {
      var all = b.getStatements();
      if (all.get(all.size() - 1) != e) return true;
      around = b.getParent();
      if (around instanceof KtScript || around instanceof KtDeclaration && !(around instanceof KtFunctionLiteral) || around instanceof KtFinallySection) return true;
      if (around instanceof KtTryExpression) return isUnused(around);
      if (around instanceof KtCatchClause) return isUnused(around.getParent());
    }
    if (around instanceof KtWhenEntry) return isUnused(around.getParent());
    if (!(around instanceof KtContainerNodeForControlStructureBody)) return false;
    return around.getParent() instanceof KtLoopExpression || isUnused(around.getParent());
  }

  /** The words for a statement. */
  static List<String> statement(PsiElement e) {
    var words = new ArrayList<String>();
    if (isAlone(e)) words.add("alone");
    if ((e instanceof KtCallExpression || e instanceof KtIfExpression || e instanceof KtWhenExpression || e instanceof KtTryExpression || isOperation(e)) && isUnused(e)) words.add("unused");
    return words;
  }

  /** A name that isn't called, with the names before it. */
  static void reference(KtExpression e, String parent) {
    var around = e.getParent();
    if (around instanceof KtCallExpression c && c.getCalleeExpression() == e && (c.getValueArgumentList() != null || !c.getLambdaArguments().isEmpty())
        || around instanceof KtTypeConstraint || around instanceof KtValueArgumentName || around instanceof KtCallableReferenceExpression r && r.getCallableReference() == e
        || around instanceof KtInstanceExpressionWithLabel || e instanceof KtLabelReferenceExpression) return;
    // `List<A>` in `List<A>::size` is a call to the parser.
    PsiElement one = around instanceof KtCallExpression ? around : e;
    var whole = whole(one);
    if (whole.getParent() instanceof KtDotQualifiedExpression q && q.getReceiverExpression() == whole && isName(q.getSelectorExpression())) return;
    var name = fullPath(whole);
    var words = new ArrayList<String>();
    if (name == null) {
      name = "";
      PsiElement at = whole;
      while (at instanceof KtDotQualifiedExpression q && isName(q.getSelectorExpression())) {
        name = "." + ((KtNameReferenceExpression) q.getSelectorExpression()).getReferencedName() + name;
        at = q.getReceiverExpression();
      }
      if (at instanceof KtSafeQualifiedExpression s) {
        if (name.isEmpty()) words.add("safe-call");
        name = "." + (s.getSelectorExpression() instanceof KtNameReferenceExpression n ? n.getReferencedName() : s.getSelectorExpression().getText()) + name;
      }
    }
    if (isAlone(one)) words.add("alone");
    if (isUnused(one)) words.add("unused");
    line(at(e.getTextOffset()), "reference", name, detail("in", parent), name.startsWith(".") ? detail("written", oneLine(whole)) : null, branches(e), details("words", words));
  }

  /** Like `path`, but can start with `this` or `super`. */
  static String fullPath(PsiElement e) {
    if (e instanceof KtThisExpression) return "this";
    if (e instanceof KtSuperExpression) return "super";
    if (e instanceof KtCallExpression c && c.getValueArgumentList() == null && c.getLambdaArguments().isEmpty()) return c.getCalleeExpression().getText();
    if (e instanceof KtNameReferenceExpression n) return n.getReferencedName();
    if (e instanceof KtDotQualifiedExpression q && isName(q.getSelectorExpression())) {
      var prefix = fullPath(q.getReceiverExpression());
      return prefix == null ? null : prefix + "." + ((KtNameReferenceExpression) q.getSelectorExpression()).getReferencedName();
    }
    return null;
  }

  static boolean isName(PsiElement e) {
    return e instanceof KtNameReferenceExpression;
  }

  /** The last name in the target of an assignment. */
  static String lastName(PsiElement e) {
    if (e instanceof KtNameReferenceExpression n) return n.getReferencedName();
    if (e instanceof KtQualifiedExpression q) return lastName(q.getSelectorExpression());
    if (e instanceof KtArrayAccessExpression a) return lastName(a.getArrayExpression());
    if (e instanceof KtCallExpression c) return lastName(c.getCalleeExpression());
    if (e instanceof KtPostfixExpression p) return lastName(p.getBaseExpression());
    return "";
  }

  static void value(String kind, PsiElement e, String owner, String... more) {
    if (e == null) return;
    var values = new ArrayList<String>();
    if (!kind.equals("target")) value(e instanceof KtWhenConditionWithExpression c ? c.getExpression() : e instanceof KtExpression x ? x : null, values);
    var words = new ArrayList<String>(List.of(more));
    words.addAll(literal(e instanceof KtWhenConditionWithExpression c ? c.getExpression() : e));
    line(at(e.getTextRange().getStartOffset()), kind, "", detail("in", owner), detail("written", oneLine(e)), branches(e),
        details("words", words), details("evaluates-to", values));
  }

  /** The body of a function or constructor. What literal it consists of isn't said. */
  static void body(KtExpression e, String owner) {
    code("body", e, owner, false);
  }

  /** `e` is a block or an expression. */
  static void code(String kind, KtExpression e, String owner, String... more) {
    code(kind, e, owner, true, more);
  }

  static void code(String kind, KtExpression e, String owner, boolean literals, String... more) {
    var words = new ArrayList<String>(List.of(more));
    var statements = e instanceof KtBlockExpression b ? b.getStatements() : List.of(e);
    // A block with an arrow is a lambda.
    if (e instanceof KtLambdaExpression l) statements = l.getBodyExpression() == null ? List.of() : l.getBodyExpression().getStatements();
    if (statements.isEmpty()) words.add("empty");
    else {
      var last = statements.get(statements.size() - 1);
      if (last instanceof KtReturnExpression || last instanceof KtThrowExpression || last instanceof KtBreakExpression || last instanceof KtContinueExpression) words.add("leaving");
      if (literals && statements.size() == 1 && !(e instanceof KtLambdaExpression l && l.getFunctionLiteral().getArrow() != null)) words.addAll(literal(last));
    }
    line(at(e.getTextRange().getStartOffset()), kind, "", detail("in", owner), branches(e), details("words", words));
  }

  static List<String> literal(PsiElement e) {
    if (e instanceof KtPrefixExpression p && p.getOperationToken() == KtTokens.MINUS && p.getBaseExpression() instanceof KtConstantExpression c && literal(c).contains("number")) return List.of("number");
    if (e instanceof KtStringTemplateExpression) return List.of("string");
    if (!(e instanceof KtConstantExpression c)) return List.of();
    var text = c.getText();
    return text.equals("null") ? List.of("null") : text.equals("true") || text.equals("false") ? List.of("boolean") : text.startsWith("'") ? List.of() : List.of("number");
  }

  /** The lambda or setter that takes a parameter. */
  static String takenBy(KtParameter p) {
    if (!(p.getParent() instanceof KtParameterList list)) return null;
    if (list.getParent() instanceof KtFunctionLiteral f) return "lambda @" + at(f.getTextRange().getStartOffset());
    return list.getParent() instanceof KtPropertyAccessor a ? "accessor " + (a.isGetter() ? "get" : "set") + "@" + at(a.getNamePlaceholder().getTextOffset()) : null;
  }

  /** A name from a lambda, a setter, a loop or something that's taken apart. */
  static void bound(String kind, KtNamedDeclaration d, KtTypeReference type, List<KtAnnotationEntry> annotations, List<String> words, String parent) {
    var all = new ArrayList<String>(words);
    nullable(type, all);
    var keyword = d instanceof KtDestructuringDeclarationEntry x ? (x.getOwnValOrVarKeyword() != null ? x.getOwnValOrVarKeyword() : ((KtDestructuringDeclaration) x.getParent()).getValOrVarKeyword()) : d instanceof KtParameter p ? p.getValOrVarKeyword() : null;
    var pos = at(d.getNameIdentifier().getTextOffset());
    line(pos, kind, d.getName(), detail("in", parent), branches(d), details("words", all),
        details("modifiers", keyword == null ? List.of() : List.of(keyword.getText())), details("annotations", annotations(annotations)));
    form("type", type, kind + " " + d.getName() + "@" + pos, d);
  }

  static boolean isEntity(KtParameter p) {
    if (p.getNameIdentifier() == null || !(p.getParent() instanceof KtParameterList list)) return false;
    return list.getParent() instanceof KtNamedFunction f && f.getNameIdentifier() != null
        || list.getParent() instanceof KtConstructor<?>;
  }

  static String simple(String kind, KtNamedDeclaration d, String parent) {
    var pos = at(d.getNameIdentifier().getTextOffset());
    line(pos, kind, d.getName(), detail("in", parent), branches(d), details("annotations", annotations(((KtDeclaration) d).getAnnotationEntries())));
    return kind + " " + d.getName() + "@" + pos;
  }

  static List<String> modifiers(KtModifierListOwner d) {
    var words = new ArrayList<String>();
    var list = d.getModifierList();
    if (list != null)
      for (var c = list.getFirstChild(); c != null; c = c.getNextSibling())
        if (c instanceof LeafPsiElement && !(c instanceof PsiWhiteSpace) && !(c instanceof PsiComment)) words.add(c.getText());
    return words;
  }

  static List<String> declarationWords(KtModifierListOwner d, String parent) {
    var words = new ArrayList<String>();
    if (parent == null) words.add("top-level");
    else if (!(d.getParent() instanceof KtClassBody)) words.add("local");
    return words;
  }

  static List<String> annotations(Collection<KtAnnotationEntry> entries) {
    return entries.stream().map(a -> typeName(a.getTypeReference().getTypeElement())).toList();
  }

  static String typeName(KtTypeElement t) {
    if (t instanceof KtNullableType n) return typeName(n.getInnerType());
    if (t instanceof KtDynamicType) return "dynamic";
    if (t instanceof KtIntersectionType i) return i.getLeftTypeRef() == null ? "" : typeName(i.getLeftTypeRef().getTypeElement());
    if (t instanceof KtUserType u) {
      var q = u.getQualifier();
      return (q == null ? "" : typeName(q) + ".") + u.getReferencedName();
    }
    return "";
  }

  /** The type without parentheses and question marks. */
  static KtTypeElement bare(KtTypeReference ref) {
    var t = ref == null ? null : ref.getTypeElement();
    while (t instanceof KtNullableType n) t = n.getInnerType();
    return t;
  }

  static void nullable(KtTypeReference ref, List<String> words) {
    if (ref != null && ref.getTypeElement() instanceof KtNullableType) words.add("nullable");
  }

  static void form(String kind, KtTypeReference ref, String owner, PsiElement place) {
    if (ref != null) form(kind, ref, ref, List.of(), owner, place);
  }

  /** Lists a type and everything in it. `all` also has the `in` or `out` before it. */
  static void form(String kind, KtTypeReference ref, PsiElement all, List<String> more, String owner, PsiElement place) {
    var words = new ArrayList<String>();
    nullable(ref, words);
    if (bare(ref) instanceof KtFunctionType) words.add("function-type");
    var modifiers = new ArrayList<String>(more);
    var annotations = new ArrayList<String>();
    // Parentheses can put a modifier list in a nullable type.
    for (var l : PsiTreeUtil.findChildrenOfType(ref, KtModifierList.class)) {
      var p = l.getParent();
      while (p instanceof KtNullableType) p = p.getParent();
      if (p != ref) continue;
      for (var c = l.getFirstChild(); c != null; c = c.getNextSibling())
        if (c instanceof LeafPsiElement && !(c instanceof PsiWhiteSpace) && !(c instanceof PsiComment)) modifiers.add(c.getText());
      annotations.addAll(annotations(l.getAnnotationEntries()));
    }
    var name = typeName(ref.getTypeElement());
    var me = shape(kind, name, all, words, modifiers, owner, place);
    for (var a : annotations) line(me.substring(me.lastIndexOf('@') + 1), "annotation", a, detail("in", me), branches(place));
    var t = bare(ref);
    if (t instanceof KtIntersectionType i) t = bare(i.getLeftTypeRef());
    if (t instanceof KtFunctionType f) {
      form("receiver", f.getReceiverTypeReference(), me, place);
      for (var p : f.getParameters()) form("input", p.getTypeReference(), me, place);
      form("result", f.getReturnTypeReference(), me, place);
    }
    if (t instanceof KtUserType u) {
      if (u.getQualifier() != null) arguments(u.getQualifier(), me, place);
      arguments(u.getTypeArgumentList(), me, place);
    }
  }

  static String shape(String kind, String name, PsiElement e, List<String> words, List<String> modifiers, String owner, PsiElement place) {
    var pos = at(e.getTextRange().getStartOffset());
    line(pos, kind, name, detail("in", owner), detail("written", oneLine(e)), branches(place), details("words", words), details("modifiers", modifiers));
    return kind + " " + name + "@" + pos;
  }

  static void arguments(KtUserType t, String owner, PsiElement place) {
    if (t.getQualifier() != null) arguments(t.getQualifier(), owner, place);
    arguments(t.getTypeArgumentList(), owner, place);
  }

  static void arguments(KtTypeArgumentList list, String owner, PsiElement place) {
    if (list == null) return;
    for (var a : list.getArguments()) {
      var kind = a.getProjectionKind();
      if (kind == KtProjectionKind.STAR) shape("type-argument", "*", a, List.of(), List.of(), owner, place);
      else form("type-argument", a.getTypeReference(), a, kind == KtProjectionKind.IN ? List.of("in") : kind == KtProjectionKind.OUT ? List.of("out") : List.of(), owner, place);
    }
  }

  static void typeParameters(KtTypeParameterListOwner d, String owner) {
    for (var t : d.getTypeParameters()) {
      var me = shape("type-parameter", t.getName(), t, List.of(), modifiers(t), owner, d);
      for (var a : annotations(t.getAnnotationEntries())) line(me.substring(me.lastIndexOf('@') + 1), "annotation", a, detail("in", me), branches(d));
      form("type", t.getExtendsBound(), me, d);
      for (var c : d.getTypeConstraints())
        if (c.getSubjectTypeParameterName() != null && c.getSubjectTypeParameterName().getReferencedName().equals(t.getName())) form("type", c.getBoundTypeReference(), me, d);
    }
  }

  static String function(KtNamedFunction f, String parent) {
    var words = declarationWords(f, parent);
    nullable(f.getTypeReference(), words);
    var values = new ArrayList<String>();
    if (!f.hasBlockBody()) value(f.getBodyExpression(), values);
    if (f.getBodyExpression() != null)
      for (var r : PsiTreeUtil.findChildrenOfType(f.getBodyExpression(), KtReturnExpression.class))
        if (r.getTargetLabel() == null && returnTarget(r) == f) value(r.getReturnedExpression(), values);
    var pos = at(f.getNameIdentifier().getTextOffset());
    line(pos, "function", f.getName(), detail("in", parent), branches(f), details("words", words), details("modifiers", modifiers(f)),
        details("annotations", annotations(f.getAnnotationEntries())), details("evaluates-to", values));
    var me = "function " + f.getName() + "@" + pos;
    typeParameters(f, me);
    form("receiver", f.getReceiverTypeReference(), me, f);
    if (f.getTypeReference() == null && f.getEqualsToken() == null) line(pos, "result", "Unit", detail("in", me), branches(f));
    form("result", f.getTypeReference(), me, f);
    if (f.getBodyExpression() != null) body(f.getBodyExpression(), me);
    return me;
  }

  /** An `init` block or a secondary constructor. */
  static String initializer(KtDeclaration d, String parent) {
    var kind = d instanceof KtSecondaryConstructor ? "constructor" : "init";
    var pos = at(d.getNode().findChildByType(d instanceof KtSecondaryConstructor ? KtTokens.CONSTRUCTOR_KEYWORD : KtTokens.INIT_KEYWORD).getStartOffset());
    line(pos, kind, kind, detail("in", parent), branches(d), details("modifiers", modifiers(d)), details("annotations", annotations(d.getAnnotationEntries())));
    var me = kind + " " + kind + "@" + pos;
    var body = d instanceof KtSecondaryConstructor c ? c.getBodyExpression() : ((KtClassInitializer) d).getBody();
    if (body != null) body(body, me);
    return me;
  }

  static PsiElement returnTarget(PsiElement e) {
    var p = e.getParent();
    while (!(p instanceof KtNamedFunction || p instanceof KtPropertyAccessor || p instanceof KtSecondaryConstructor
        || p instanceof KtClassOrObject)) p = p.getParent();
    return p;
  }

  static void value(KtExpression e, List<String> values) {
    while (e instanceof KtParenthesizedExpression p) e = p.getExpression();
    if (isOperation(e)) values.add(at(e.getTextRange().getStartOffset()));
    if (e instanceof KtQualifiedExpression q) e = q.getSelectorExpression();
    if (e instanceof KtNameReferenceExpression || e instanceof KtThisExpression) values.add(at(e.getTextRange().getStartOffset()));
    if (e instanceof KtCallExpression c && c.getCalleeExpression() instanceof KtNameReferenceExpression n) values.add(at(n.getTextOffset()));
  }

  static String type(KtClassOrObject c, String parent) {
    var words = declarationWords(c, parent);
    var kind = c instanceof KtObjectDeclaration ? "object" : c instanceof KtClass k && k.isInterface() ? "interface"
        : c instanceof KtClass k && k.isEnum() ? "enum" : "class";
    var id = c.getNameIdentifier();
    var name = id == null ? "Companion" : c.getName();
    var pos = at(id == null ? ((KtObjectDeclaration) c).getObjectKeyword().getTextOffset() : id.getTextOffset());
    line(pos, kind, name, detail("in", parent), branches(c), details("words", words), details("modifiers", modifiers(c)),
        details("annotations", annotations(c.getAnnotationEntries())));
    var me = kind + " " + name + "@" + pos;
    typeParameters(c, me);
    for (var s : c.getSuperTypeListEntries()) form("supertype", s.getTypeReference(), me, c);
    return me;
  }

  static String property(KtProperty p, String parent) {
    var words = declarationWords(p, parent);
    nullable(p.getTypeReference(), words);
    var modifiers = modifiers(p);
    modifiers.add(p.isVar() ? "var" : "val");
    for (var a : p.getAccessors()) for (var m : modifiers(a)) modifiers.add(m + (a.isGetter() ? " get" : " set"));
    var values = new ArrayList<String>();
    if (p.hasDelegate()) {
      words.add("delegated");
      value(p.getDelegateExpression(), values);
    } else value(p.getInitializer(), values);
    var pos = at(p.getNameIdentifier().getTextOffset());
    line(pos, "property", p.getName(), detail("in", parent), branches(p), details("words", words), details("modifiers", modifiers),
        details("annotations", annotations(p.getAnnotationEntries())), details("evaluates-to", values));
    var me = "property " + p.getName() + "@" + pos;
    typeParameters(p, me);
    form("receiver", p.getReceiverTypeReference(), me, p);
    form("type", p.getTypeReference(), me, p);
    for (var a : p.getAccessors()) {
      var place = at(a.getNamePlaceholder().getTextOffset());
      var name = a.isGetter() ? "get" : "set";
      line(place, "accessor", name, detail("in", me), branches(a), details("modifiers", modifiers(a)));
      var it = "accessor " + name + "@" + place;
      for (var n : annotations(a.getAnnotationEntries())) line(place, "annotation", n, detail("in", it), branches(a));
      if (a.getBodyExpression() != null) body(a.getBodyExpression(), it);
    }
    return me;
  }

  static String parameter(KtParameter p, String parent) {
    var words = new ArrayList<String>();
    nullable(p.getTypeReference(), words);
    var modifiers = modifiers(p);
    if (p.hasValOrVar()) words.add("property");
    if (p.hasValOrVar()) modifiers.add(p.isMutable() ? "var" : "val");
    var pos = at(p.getNameIdentifier().getTextOffset());
    line(pos, "parameter", p.getName(), detail("in", parent), branches(p), detail("default", oneLine(p.getDefaultValue())),
        details("words", words), details("modifiers", modifiers), details("annotations", annotations(p.getAnnotationEntries())));
    var me = "parameter " + p.getName() + "@" + pos;
    form("type", p.getTypeReference(), me, p);
    return me;
  }

  static String call(KtCallExpression c, String parent) {
    if (!(c.getCalleeExpression() instanceof KtNameReferenceExpression callee)) return parent;
    // The parser also uses a call for the `List<A>` in `List<A>::size`.
    if (c.getValueArgumentList() == null && c.getLambdaArguments().isEmpty()) return parent;
    var name = callee.getReferencedName();
    if (c.getParent() instanceof KtDotQualifiedExpression q && q.getSelectorExpression() == c) {
      var prefix = path(q.getReceiverExpression());
      if (prefix != null) name = prefix + "." + name;
    }
    var passes = new ArrayList<String>();
    if (c.getValueArgumentList() != null) {
      for (var a : c.getValueArgumentList().getArguments()) if (a.isNamed()) passes.add(a.getArgumentName().getAsName().asString());
    }
    var pos = at(callee.getTextOffset());
    var words = new ArrayList<String>();
    if (c.getParent() instanceof KtSafeQualifiedExpression s && s.getSelectorExpression() == c) words.add("safe-call");
    if (String.valueOf(parent).equals(looping)) words.add("repeated");
    words.addAll(statement(c));
    line(pos, "call", name, detail("in", parent), branches(c), details("words", words), details("passes", passes));
    arguments(c.getTypeArgumentList(), "call " + name + "@" + pos, c);
    return "call " + name + "@" + pos;
  }

  static void caught(KtCatchClause c) {
    var parent = "try try@" + at(c.getParent().getTextRange().getStartOffset());
    var p = c.getCatchParameter();
    var pos = at(p.getNameIdentifier().getTextOffset());
    var words = new ArrayList<String>();
    if (PsiTreeUtil.findChildOfType(c.getCatchBody(), KtThrowExpression.class) != null) words.add("rethrows");
    var all = ((KtBlockExpression) c.getCatchBody()).getStatements();
    var last = all.isEmpty() ? null : all.get(all.size() - 1);
    if (last instanceof KtReturnExpression || last instanceof KtThrowExpression || last instanceof KtBreakExpression || last instanceof KtContinueExpression) words.add("leaving");
    nullable(p.getTypeReference(), words);
    line(pos, "catch", p.getName(), detail("in", parent), branches(c),
        details("words", words), details("annotations", annotations(p.getAnnotationEntries())));
    form("type", p.getTypeReference(), "catch " + p.getName() + "@" + pos, c);
  }

  static String path(KtExpression e) {
    if (e instanceof KtNameReferenceExpression n) return n.getReferencedName();
    if (e instanceof KtDotQualifiedExpression q && q.getSelectorExpression() instanceof KtNameReferenceExpression n) {
      var prefix = path(q.getReceiverExpression());
      return prefix == null ? null : prefix + "." + n.getReferencedName();
    }
    return null;
  }
}
