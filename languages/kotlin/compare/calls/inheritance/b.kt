package a

class Stop

open class Base : Root() {
    fun show(x: String) = 10
    fun fits() = 11
    open fun open(x: String) = 12
    fun inherited() = 13
    private fun hidden() = 14

    companion object {
        fun create() = 15
    }
}

open class Root {
    fun far(x: Int) = 16
}

interface Showing {
    fun shown(): Int
    fun defaulted() = 17
}

abstract class Generic<T> {
    abstract fun take(x: T): Int
}
