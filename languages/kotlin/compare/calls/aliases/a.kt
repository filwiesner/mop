package a

import b.Editor
import b.save as edit
import b.store as keep
import b.write as put
import c.write as put
import d.*
import d.close as shut

class Model {
    fun edit() = 1
    fun runIt() {
        edit()
        this.edit()
        put()
        put(1)
    }
}

class Panel : Base() {
    fun runIt() = edit()
}

open class Base {
    fun edit() = 2
}

class Holder : Holding() {
    fun runIt() = edit()
}

open class Holding {
    val edit = { 3 }
}

class Plain {
    fun runIt() = edit()
}

fun use(model: Model, editor: Editor, panel: Panel) {
    model.edit()
    editor.keep()
    panel.edit()
    edit()
    shut()
    open()
}

fun local() {
    fun edit() = 4
    edit()
}
