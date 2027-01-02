package settled

import other.*

private fun edit() {}

private fun pick(x: Int = 0): String = ""

private fun load(x: Any): String = ""

open class Base {
    fun send() {}
}

class Plain {
    fun send(x: Any) {}

    fun go() {
        send("")
        edit()
        pick()
        load("")
    }

    class Inner {
        fun go() {
            edit()
            share()
        }
    }
}

class Extended : Base() {
    fun go() {
        send()
        edit()
    }
}

fun make() = pick()

fun go() {
    val a = pick()
    convert(a)
    val b = make()
    convert(b)
    val c = load("")
    convert(c)
    edit()
    share()
    fun edit(x: Any) {}
    edit("")
}
