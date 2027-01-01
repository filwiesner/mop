package a

import b.*

class Outer : Above() {
    fun edit() = 1
    fun act() = 2
    fun wide(a: Int) = 3
    fun local(a: Int) = 4

    inner class Inner {
        fun wide(a: String) = 5
        fun go() {
            edit()
            act()
            above()
            wide(1)
            wide("a")
        }
    }

    class Apart : Beside() {
        fun go() {
            above()
            act()
        }
    }

    object Single {
        fun act() = 6
        fun go() = act()
    }

    interface Named {
        fun act() = 7
        fun go() = act()
    }

    enum class Kind {
        One {
            override fun act() = 8
            fun go() = act()
        };

        open fun act() = 9
        fun go2() = act()
    }

    fun go() {
        fun local(a: String) = 10
        local("a")
        local(1)
        Single.act()
        Kind.One.act()
        inPackage()
        starred()
        overloaded(1)
        overloaded("a")
    }
}

fun Outer.Inner.edit() = 11
fun act() = 12
fun above() = 13
fun inPackage() = 14
fun overloaded(a: Int) = 15

open class Above {
    fun above() = 16
}

open class Beside {
    companion object {
        fun act() = 17
    }
}
