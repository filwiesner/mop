package a

fun paint(block: Brush.() -> Unit) = Brush().block()
fun simply(block: () -> Unit) = block()
inline fun build(a: Int, block: Brush.(Int) -> Unit) = Brush().block(a)
