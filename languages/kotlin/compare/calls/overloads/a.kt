package a

fun show() = 1
fun show(a: Int) = 2
fun show(a: String) = 3
fun show(a: String, b: Int = 1) = 4
fun show(vararg a: Boolean) = 5
fun show(a: Any) = 6
fun show(a: Int, then: () -> Unit) = 7

fun wide(a: Any) = 1
fun wide(a: CharSequence) = 2
fun wide(a: Number) = 3

fun optional(a: Int = 1) = 1
fun optional() = 2

fun named(first: Int, second: String = "") = 1
fun named(second: String, third: Int = 1) = 2

fun <T> any(a: T) = 1
fun any(a: List<Int>) = 2

fun use(text: String, count: Int, long: Long, items: List<Int>, other: Any) {
    show()
    show(1)
    show("a")
    show(text)
    show(count)
    show("a", 2)
    show("a", b = 2)
    show(true, false)
    show(other)
    show(items)
    show(1) { }
    show(long)
    wide("a")
    wide(1)
    wide(other)
    optional()
    optional(1)
    named(1)
    named(second = "a", first = 1)
    named("a", 2)
    any(items)
    any(1)
}
