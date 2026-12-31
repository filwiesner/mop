package a

open class Base {
    open fun edit(x: Int = 0) = 1
    open fun two(x: Int = 0, y: String) = 2
    open fun kept(x: Int = 0) = 3
    open fun other(x: Int = 0) = 4
    open fun other(x: String) = 5
}

class Panel : Base() {
    override fun edit(x: Int) = 6
    override fun two(x: Int, y: String) = 7
    override fun other(x: Int) = 8

    fun use() {
        edit()
        edit(1)
        this.edit()
        two(y = "a")
        kept()
        other()
        other("a")
        other(1)
    }
}

open class Middle : Base() {
    override fun edit(x: Int) = 9
}

class Lower : Middle() {
    override fun edit(x: Int) = 10
    fun use() = edit()
}

class Same : Middle() {
    fun use() = edit()
}

interface Editing {
    fun change(x: Int = 0): Int
    fun done(block: () -> Unit, x: Int = 0): Int
}

class Editor : Editing {
    override fun change(x: Int) = 11
    override fun done(block: () -> Unit, x: Int) = 12
    fun use() {
        change()
        done({ })
    }
}

open class Generic<T> {
    open fun take(x: T? = null, y: Int = 0) = 13
}

class Typed : Generic<String>() {
    override fun take(x: String?, y: Int) = 14
    fun use() {
        take()
        take("a")
    }
}

abstract class Library : AbstractList<Int>() {
    fun use() {
        subList(0, 1)
        add()
    }
    fun add() = 15
}

fun edit() = 16
fun change() = 17
fun take() = 18

class Outer {
    fun edit() = 19

    inner class Inner : Base() {
        override fun edit(x: Int) = 20
        fun use() = edit()
    }
}

fun Panel.edit() = 21

fun use(panel: Panel, base: Base, editor: Editor, editing: Editing, lower: Lower, typed: Typed) {
    panel.edit()
    panel.edit(1)
    panel.two(y = "b")
    base.edit()
    editor.change()
    editing.change()
    editor.done({ }, 1)
    lower.edit()
    typed.take()
}
