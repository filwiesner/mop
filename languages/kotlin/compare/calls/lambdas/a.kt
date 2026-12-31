package a

class Panel {
    val block: Brush.() -> Unit = { draw() }
    val plain: () -> Unit = { draw() }
    val other: (Brush) -> Unit = { draw(); it.draw() }
    val model = Model()

    fun draw() = 1
    fun only() = 2

    fun go(brush: Brush, scope: Scope) {
        with(brush) { draw(); only() }
        brush.apply { draw(); only(); this@Panel.draw() }
        brush.let { draw(); it.draw() }
        brush.also { draw() }
        brush.run { draw() }
        run { draw() }
        paint { draw() }
        simply { draw() }
        build(1) { draw() }
        scope.paint2 { draw() }
        listOf(1).forEach { draw() }
        listOf(1).map { only() }
        with(brush) { model.draw() }
        with(scope) { simply { draw() } }
        simply { with(brush) { draw() } }
        val late = fun Brush.() { draw() }
        val named = Brush::draw
        late(brush)
        named(brush)
        buildString { append("a"); only() }
    }

    fun append(a: String) = 3
}

class Brush {
    fun draw() = 4
}

class Model {
    val brush = Brush()
    fun draw() = 5
}

class Scope {
    fun paint2(block: Brush.() -> Unit) = Brush().block()
}
