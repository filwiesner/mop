package c

open class Base {
    fun show(x: String) = 1
    open fun both(x: String) = 2
    fun early(x: String = "") = 3
}

open class Middle : Base() {
    open fun show(x: Any) = 4
    open fun both(x: Any) = 5
    open fun early(x: Any) = 6
}

class Child : Middle() {
    override fun show(x: Any) = 7
    override fun both(x: Any) = 8
    override fun early(x: Any) = 9

    fun test() {
        show("hello")
        show(1)
        both("hello")
        both(1)
        early()
        early(1)
    }
}

class Both : Middle() {
    override fun both(x: String) = 10
    override fun both(x: Any) = 11

    fun test() {
        both("hello")
        both(1)
    }
}

open class Taking<T> {
    open fun take(x: T) = 12
}

open class Passing<T> : Taking<T>() {
    override fun take(x: T) = 13
}

class Text : Passing<String>() {
    override fun take(x: String) = 14
    fun test() = take("hello")
}

// What it overrides is in a library.
open class Words : AbstractMutableList<Any>() {
    override val size = 0
    override fun get(index: Int): Any = ""
    override fun set(index: Int, element: Any): Any = ""
    override fun removeAt(index: Int): Any = ""
    override fun add(index: Int, element: Any) {}
    fun add(element: String) = 15
}

class Lines : Words() {
    override fun add(element: Any) = true
    fun test() {
        add("hello")
    }
}

fun use(child: Child, both: Both, text: Text, lines: Lines) {
    child.show("hello")
    child.show(1)
    both.both("hello")
    text.take("hello")
    lines.add("hello")
}

class Route {
    class Stop
}

interface Riding {
    fun ride(stop: Route.Stop): Int
}

class Rider : AbstractList<Int>(), Riding {
    override val size = 0
    override fun get(index: Int) = 0
    override fun ride(stop: c.Route.Stop) = 16
    fun test(stop: Route.Stop) = ride(stop)
}
