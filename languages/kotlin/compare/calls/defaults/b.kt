package b

open class Base {
    open fun run2(x: Int = 0, block: () -> Unit) = 1
    open fun named(first: Int, second: Int = 0) = 2
    open fun many(vararg x: Int, y: Int = 0) = 3
    open fun both(x: Int = 0) = 4
    open fun String.member(x: Int = 0) = 5
    protected open fun kept(x: Int = 0) = 6
}

interface Both {
    fun both(x: Int): Int
}

class Panel : Base(), Both {
    override fun run2(x: Int, block: () -> Unit) = 7
    override fun named(first: Int, second: Int) = 8
    override fun many(vararg x: Int, y: Int) = 9
    override fun both(x: Int) = 10
    override fun String.member(x: Int) = 11
    public override fun kept(x: Int) = 12
    fun both() = 13

    fun use() {
        run2 { }
        run2(1) { }
        named(1)
        named(first = 2)
        many()
        many(1, 2)
        both()
        both(1)
        "a".member()
        kept()
    }
}

class Delegated(val base: Both) : Both by base {
    fun use() = both(1)
}

enum class Kind {
    One {
        override fun edit(x: Int) = 14
        fun use() = edit()
    };

    open fun edit(x: Int = 0) = 15
    fun use2() = edit()
}

fun anonymous() {
    val base = object : Base() {
        override fun named(first: Int, second: Int) = 16
        fun use() = named(1)
    }
    base.named(1)
}

fun <T : Base> generic(base: T, panel: Panel) {
    base.named(1)
    panel.kept()
    panel.both()
}

fun kept() = 17
fun run2(block: () -> Unit) = block()
