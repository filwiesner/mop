package a

class Row {
    fun edit() = 1
    fun make(): Row? = null
    var next: Row? = null

    fun go() {
        next.edit()
        next?.edit()
    }
}

fun Row?.edit() = 2

fun use(row: Row, none: Row?) {
    row.edit()
    none.edit()
    none?.edit()
    none!!.edit()
    row.make().edit()
    row.make()?.edit()
    val same = none ?: return
    same.edit()
    val other = row.next
    other.edit()
}

fun checked(none: Row?) {
    if (none != null) none.edit()
    if (none == null) return
    none.edit()
}

fun required(none: Row?) {
    requireNotNull(none)
    none.edit()
}

fun <T : Row?> generic(row: T) {
    row.edit()
}
