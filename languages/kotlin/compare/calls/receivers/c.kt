package receivers.more

class Page {
    fun load(): Int = 1
}

class T {
    fun load(): Int = 1
}

fun load(): Lazy<String> = lazy { "" }

fun alone(): String = ""

val Page.item: String by load()

val <T> T.any: Any get() = load()

val Page.other: String get() = alone()
