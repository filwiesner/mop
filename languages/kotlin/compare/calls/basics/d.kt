package basics.more

import basics.made

typealias Byte = () -> Unit

class Widget

class Page {
    fun pick(x: Byte): String = ""
    fun pick(x: Widget): Boolean = true
    val item: String = pick {}
}

fun turn(x: Int): Boolean = true

fun turn(x: CharSequence): String = ""

val a = made()

val item: String = turn(a)
