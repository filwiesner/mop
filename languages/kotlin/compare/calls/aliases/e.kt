package e

import b.Editor as Writer

class Plain {
    fun edit() = 1
}

typealias  Spaced = Plain
typealias	Tabbed = Plain
typealias /* why */ Noted = Plain
typealias
Lined = Plain
private typealias Hidden = Plain
typealias Listed<T> = List<T>
typealias `Ticked` = Plain

fun Spaced.first() = 2
fun Tabbed.second() = edit()
fun Noted.third() = edit()
fun Lined.fourth() = edit()
fun Hidden.fifth() = edit()
fun Ticked.sixth() = edit()
fun Listed<Int>.seventh() = edit()
fun Writer.eighth() = edit()

fun edit() = 3

fun use(a: Spaced, b: Tabbed, c: Noted, d: Lined, e: Ticked, plain: Plain, writer: Writer) {
    a.edit()
    b.edit()
    c.edit()
    d.edit()
    e.edit()
    plain.first()
    a.second()
    writer.eighth()
}
