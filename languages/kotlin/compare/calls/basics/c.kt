package basics.other

class Float

class Renamed

sealed class Text {
    class String : Text()

    fun go(x: String) = pick(x)

    fun pick(x: String) = 1

    fun pick(x: Int) = 2
}

open class Up {
    class Boolean
}

class Down : Up() {
    fun go(x: Boolean) = take(x)
}

fun take(x: Any) = 3

fun take(x: kotlin.Boolean) = 4
