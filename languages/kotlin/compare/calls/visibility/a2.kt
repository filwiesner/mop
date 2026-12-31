package a

private fun mine() = 10

open class Base {
    private fun secret() = 11
    protected fun guarded() = 12
}

fun other() = mine()
