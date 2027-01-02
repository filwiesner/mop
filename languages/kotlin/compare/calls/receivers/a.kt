package receivers

private fun load(): String = ""

private fun own(): String = ""

open class Page {
    fun load(): Int = 1
}

class Bare {
    val item = load()
    val other = own()

    constructor(x: Int) {
        load()
    }

    fun go() = load()

    class Nested {
        val item = load()
    }

    companion object {
        val item = load()
    }
}

class Given(val x: String = load()) {
    fun load(): Int = 1
    fun go() = load()
}

class Extended(x: String = load(), y: Any = lazy { val z = load() })

class Above : Base(load())

open class Base(x: String)

val Page.first get() = load()

val Bare.second: Int get() {
    return load()
}

fun Bare.third() = load()

val fourth = load()

fun objects() {
    take(object : Page() {
        init {
            load()
        }
    })
    take(object : Page() {
        val x = load()
        val y by lazy { load() }
    })
    take(object {
        val x = own()
    })
    load()
}

val held = object : Page() {
    init {
        val x = load()
    }
}
