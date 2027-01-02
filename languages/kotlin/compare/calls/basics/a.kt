package basics

import basics.other.Float
import basics.other.Renamed as Double

fun convert(x: kotlin.Int): Boolean = true

fun convert(x: CharSequence): String = ""

fun own(x: Long): Boolean = true

fun own(x: String): String = ""

fun plain(x: Int): Boolean = true

fun plain(x: String): String = ""

fun imported(x: Float): Boolean = true

fun imported(x: Int): String = ""

fun renamed(x: Double): Boolean = true

fun renamed(x: Int): String = ""

fun aliased(x: Short): Boolean = true

fun aliased(x: Int): String = ""

fun go(float: Float, double: Double, short: Short) {
    val a = make()
    convert(a)
    convert(1)
    val b = long()
    own(b)
    own("")
    plain(1)
    plain("")
    imported(float)
    imported(1)
    renamed(double)
    renamed(1)
    aliased(short)
    aliased(1)
}
