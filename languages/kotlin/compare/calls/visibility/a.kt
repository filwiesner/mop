package a

import b.*
import c.Shared
import c.pick

private fun mine() = 1
fun open() = 2

class Model : Base() {
    private fun own() = 3
    fun go() {
        own()
        secret()
        guarded()
        mine()
        open()
        make()
    }

    companion object {
        private fun make() = 4
    }

    inner class Part {
        fun go() = own()
    }
}

open class Near {
    private fun close() = 5
}

class Nearer : Near() {
    fun go() = close()
}

fun close() = 6
fun secret() = 7

fun use(shared: Shared) {
    shared.edit()
    both()
    pick()
    Shared.create()
    Tools.run2()
}
