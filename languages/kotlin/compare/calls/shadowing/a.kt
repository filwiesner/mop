package a

fun edit() = 1
fun act() = 2
fun next() = 3

class Editor(val model: Model) {
    fun edit() = 4
    val act = { 5 }

    fun go(next: () -> Int) {
        edit()
        act()
        next()
        model.edit()
    }

    fun local() {
        edit()
        fun edit() = 6
        edit()
        run { edit() }
    }

    class Nested {
        fun go() = edit()
    }

    inner class Inner {
        fun go() = edit()
        fun act() = 7
        fun go2() = act()
    }
}

class Model {
    fun edit() = 8
}

object Single {
    fun edit() = 9
    fun go() = edit()
}

fun use(model: Editor) {
    model.edit()
    val before = model
    before.edit()
    if (true) {
        val model = Model()
        model.edit()
    }
    listOf(Model()).forEach { model -> model.edit() }
    for (model in listOf(Model())) {
        model.edit()
    }
    edit()
    Single.edit()
    val same: Any = model
    if (same is Model) same.edit()
    val anonymous = object {
        fun edit() = 10
        fun go() = edit()
    }
    anonymous.edit()
}

fun Any.edit() = 11
