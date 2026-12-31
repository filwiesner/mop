package d

open class Root {
    fun change() = 1
}

class First : Root() {
    class Root {
        fun change() = 2
    }
    fun use() = change()
}

class Second : Holder.Root() {
    fun use() = change()
}

open class Holder {
    open class Root {
        fun change() = 3
    }
    class Third : Root() {
        fun use() = change()
    }
}

class Heir : Holder() {
    class Fourth : Root() {
        fun use() = change()
    }
    fun use(root: Root) = root.change()
}

fun change() = 4

fun use(first: First, second: Second, third: Holder.Third, fourth: Heir.Fourth) {
    first.change()
    second.change()
    third.change()
    fourth.change()
}

interface Plugin {
    class Name {
        fun change() = 5
    }
    companion object {
        class Label {
            fun change() = 6
        }
    }
}

class Label {
    fun change() = 7
}

class First2 : Plugin {
    fun use(name: Plugin.Name, label: Label) {
        name.change()
        label.change()
    }
}
