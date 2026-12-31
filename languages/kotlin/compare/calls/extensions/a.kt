package a

import b.Editor
import b.outside
import b.Tools.inside

open class Row {
    fun edit() = 1
    fun draw() {
        edit()
        style()
        plain()
        shared()
    }

    companion object {
        fun shared() = 2
    }
}

class Wide : Row() {
    fun draw2() {
        style()
        this.style()
        plain()
    }
}

fun Row.edit() = 3
fun Row.style() = 4
fun Wide.style() = 5
fun Row.shared() = 6
fun Row.plain() = 7
fun plain() = 8
fun <T> T.anything() = 9
fun Any.loose() = 10
fun Row?.maybe() = 11
fun List<Int>.total() = 12
fun List<String>.count2() = 13
fun String.shout() = 14
fun Int.shout() = 15

fun Row.go() {
    edit()
    style()
    plain()
    draw()
}

fun use(row: Row, wide: Wide, none: Row?, editor: Editor, items: List<Int>, name: String) {
    row.edit()
    row.style()
    wide.style()
    row.plain()
    plain()
    row.anything()
    row.loose()
    none.maybe()
    none?.style()
    editor.outside()
    editor.inside()
    items.total()
    name.shout()
    name.trim()
    1.shout()
}
