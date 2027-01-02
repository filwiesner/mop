package settled

fun pick(): Int = 1

fun load(x: String): Int = 1

fun send(x: String) {}

fun Plain.send(x: String) {}

fun convert(x: String): Boolean = true

fun convert(x: Int): Double = 1.0
