package a

class Panel : Base(), Showing {
    fun show(x: Any) = 1
    fun fits(x: Int = 1) = 2
    override fun open(x: String) = 3
    override fun shown() = 4

    fun draw(stop: Stop) {
        show("hello")
        show(1)
        this.show("hello")
        fits()
        open("a")
        super.open("a")
        inherited()
        far(1)
        shown()
        defaulted()
        create()
        hidden()
        take(stop)
    }

    class Nested {
        fun draw() = create()
    }

    inner class Inner : Other() {
        fun draw() {
            inherited()
            open("b")
        }
    }
}

open class Other {
    fun inherited() = 5
}

class Typed : Generic<String>() {
    override fun take(x: String) = 6
    fun draw() {
        take("a")
    }
}

fun hidden() = 7
fun take(x: Stop) = 8

fun use(panel: Panel, base: Base, showing: Showing) {
    panel.show("hello")
    panel.open("a")
    panel.inherited()
    panel.shown()
    base.open("a")
    showing.shown()
    showing.defaulted()
    Panel().far(2)
}
