package a

import b.Imported
import b.Renamed as Row
import c.*

class State {
    fun edit() = 1
}

class Row2 {
    fun edit() = 2
}

open class Base {
    class State {
        fun edit() = 3
    }
    fun make() = State()
}

interface Holding {
    class Part {
        fun edit() = 4
    }
}

class Part {
    fun edit() = 5
}

class Panel : Base(), Holding {
    fun use(state: State, part: Part, own: Own) {
        state.edit()
        part.edit()
        own.edit()
        val made = State()
        made.edit()
        val other = make()
        other.edit()
    }

    class Own {
        fun edit() = 6
    }
}

class Own {
    fun edit() = 7
}

class Starred {
    fun edit() = 8
}

class Imported2 {
    fun edit() = 9
}

fun use(state: State, row: Row, imported: Imported, starred: Starred, only: OnlyStarred, own: Panel.Own, base: Base.State) {
    state.edit()
    row.edit()
    imported.edit()
    starred.edit()
    only.edit()
    own.edit()
    base.edit()
}

fun <State : Row2> generic(state: State) {
    state.edit()
}

fun local(state: State) {
    class Row2 {
        fun edit() = 10
        fun go() = edit()
    }
    Row2().edit()
    val row = Row2()
    row.edit()
}

class Boxed<Part : Row2>(val part: Part) {
    fun use() = part.edit()
}

fun Base.State.named() = edit()

fun Panel.go(own: Own) {
    own.edit()
}
