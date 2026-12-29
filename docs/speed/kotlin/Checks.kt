package bench

import com.intellij.lang.ASTNode
import org.jetbrains.kotlin.KtNodeTypes
import org.jetbrains.kotlin.lexer.KtTokens

/** All 14 checks, looking at each node once. Reports the name of the check and the node to point at. */
abstract class Checks {
    abstract fun report(check: String, at: ASTNode)

    fun walk(node: ASTNode) {
        var child = node.firstChildNode
        while (child != null) {
            // Leaves have no children, and none of the checks start at one.
            if (child.firstChildNode != null) {
                check(child)
                walk(child)
            }
            child = child.treeNext
        }
    }

    fun check(node: ASTNode) {
        when (node.elementType) {
            KtNodeTypes.CALL_EXPRESSION -> call(node)
            KtNodeTypes.FUN -> function(node)
            KtNodeTypes.PROPERTY -> property(node)
            KtNodeTypes.IMPORT_DIRECTIVE -> if (node.findChildByType(KtTokens.MUL) != null) report("wildcard", node)
            KtNodeTypes.CLASS, KtNodeTypes.OBJECT_DECLARATION -> type(node)
            KtNodeTypes.ENUM_ENTRY -> node.findChildByType(KtTokens.IDENTIFIER)?.let { if (!capital(it.name(), true)) report("enum-name", it) }
            KtNodeTypes.CATCH -> catch(node)
            KtNodeTypes.THROW -> thrown(node)
            KtNodeTypes.RETURN -> returned(node)
        }
    }

    private fun call(node: ASTNode) {
        val callee = node.firstChildNode
        if (callee.elementType != KtNodeTypes.REFERENCE_EXPRESSION) return
        when (callee.textLength) {
            4 -> if (callee.has("TODO")) report("not-implemented", callee)
            19 -> if (callee.has("NotImplementedError")) report("not-implemented", callee)
            2 -> if (callee.has("gc")) collection(node)
            15 -> if (callee.has("runFinalization")) collection(node)
        }
    }

    private fun collection(node: ASTNode) {
        val parent = node.treeParent
        if (parent.elementType != KtNodeTypes.DOT_QUALIFIED_EXPRESSION) return
        val receiver = parent.firstChildNode
        if (receiver !== node && (receiver.has("System") || receiver.has("Runtime.getRuntime()"))) report("garbage-collection", node)
    }

    private fun function(node: ASTNode) {
        val name = node.findChildByType(KtTokens.IDENTIFIER) ?: return
        val parameters = node.findChildByType(KtNodeTypes.VALUE_PARAMETER_LIST) ?: return
        val modifiers = node.findChildByType(KtNodeTypes.MODIFIER_LIST)
        if (modifiers?.findChildByType(KtTokens.OVERRIDE_KEYWORD) != null) return
        val written = name.name()
        if (written[0] !in 'a'..'z' && written.all(::simple) && !composable(modifiers) && !returns(parameters, written)) report("function-name", name)
        if (parameters(parameters, "parameter-name") >= 6) report("many-parameters", name)
    }

    private fun returns(parameters: ASTNode, name: CharSequence): Boolean {
        var next = parameters.treeNext
        while (next != null) {
            if (next.elementType == KtNodeTypes.TYPE_REFERENCE) return next.has(name)
            next = next.treeNext
        }
        return false
    }

    private fun composable(modifiers: ASTNode?): Boolean {
        var next = modifiers?.firstChildNode
        while (next != null) {
            if (next.elementType == KtNodeTypes.ANNOTATION_ENTRY && next.has("@Composable")) return true
            next = next.treeNext
        }
        return false
    }

    /** Checks the names, and returns how many there are. */
    private fun parameters(list: ASTNode, check: String): Int {
        var count = 0
        var next = list.firstChildNode
        while (next != null) {
            if (next.elementType == KtNodeTypes.VALUE_PARAMETER) {
                count++
                val name = next.findChildByType(KtTokens.IDENTIFIER)
                if (name != null && !small(name.name()) && next.findChildByType(KtNodeTypes.MODIFIER_LIST)?.findChildByType(KtTokens.OVERRIDE_KEYWORD) == null) report(check, name)
            }
            next = next.treeNext
        }
        return count
    }

    private fun property(node: ASTNode) {
        if (node.findChildByType(KtNodeTypes.MODIFIER_LIST)?.findChildByType(KtTokens.LATEINIT_KEYWORD) != null) {
            report("lateinit", node.findChildByType(KtTokens.IDENTIFIER) ?: node)
        }
    }

    private fun type(node: ASTNode) {
        val name = node.findChildByType(KtTokens.IDENTIFIER) ?: return
        if (!capital(name.name(), false)) report("class-name", name)
        node.findChildByType(KtNodeTypes.PRIMARY_CONSTRUCTOR)?.findChildByType(KtNodeTypes.VALUE_PARAMETER_LIST)?.let { parameters(it, "constructor-parameter-name") }
    }

    private fun catch(node: ASTNode) {
        val caught = node.findChildByType(KtNodeTypes.VALUE_PARAMETER_LIST)?.findChildByType(KtNodeTypes.VALUE_PARAMETER) ?: return
        val type = caught.findChildByType(KtNodeTypes.TYPE_REFERENCE)
        if (type != null && type.text in CAUGHT) report("generic-catch", node)
        val body = node.findChildByType(KtNodeTypes.BLOCK) ?: return
        var next = body.firstChildNode
        while (next != null) {
            val kind = next.elementType
            if (kind != KtTokens.LBRACE && kind != KtTokens.RBRACE && kind != KtTokens.WHITE_SPACE) return
            next = next.treeNext
        }
        val name = caught.findChildByType(KtTokens.IDENTIFIER)?.name() ?: return
        if (name != "_" && !name.startsWith("ignore") && !name.startsWith("expected")) report("empty-catch", node)
    }

    private fun thrown(node: ASTNode) {
        val callee = node.findChildByType(KtNodeTypes.CALL_EXPRESSION)?.firstChildNode ?: return
        if (callee.text in THROWN) report("generic-throw", node)
    }

    private fun returned(node: ASTNode) {
        var parent = node.treeParent
        while (parent != null && parent.elementType != KtNodeTypes.FUN) {
            if (parent.elementType == KtNodeTypes.FINALLY) return report("return-from-finally", node)
            parent = parent.treeParent
        }
    }

    private companion object {
        val THROWN = hashSetOf("Error", "Exception", "RuntimeException", "Throwable")
        val CAUGHT = THROWN + hashSetOf("ArrayIndexOutOfBoundsException", "IllegalMonitorStateException", "IndexOutOfBoundsException", "NullPointerException")

        fun simple(c: Char) = c in 'a'..'z' || c in 'A'..'Z' || c in '0'..'9' || c == '_'

        fun ASTNode.has(text: CharSequence) = textLength == text.length && this.text.contentEquals(text)

        fun ASTNode.name(): String = text.let { if (it[0] == '`') it.substring(1, it.length - 1) else it }

        fun small(name: String) = name[0] in 'a'..'z' && name.all { it != '_' && simple(it) }

        fun capital(name: String, underscore: Boolean) = name[0] in 'A'..'Z' && name.all { (underscore || it != '_') && simple(it) }
    }
}
