class Base {
  func edit(_ x: Int = 0) {}
  func kept(x: Int = 0) {}
  func other(_ x: Int = 0) {}
  func other(_ x: String) {}
}

class Panel: Base {
  override func edit(_ x: Int = 1) {}
  override func other(_ x: Int) {}
  func use() {
    edit()
    edit(1)
    kept()
    other("a")
    other(1)
  }
}

class Lower: Panel {
  func use2() {
    edit()
    other("b")
  }
}

class Bare: Base {
  override func edit(_ x: Int) {}
  func use() { edit(2) }
}

protocol Editing {
  func change(_ x: Int)
}

extension Editing {
  func change(_ x: Int = 0) {}
}

struct Editor: Editing {
  func change(_ x: Int) {}
  func use() {
    change()
    change(1)
  }
}

func change() {}

func use(panel: Panel, editor: Editor, any: any Editing) {
  panel.edit()
  panel.other("a")
  editor.change()
  editor.change(1)
  any.change()
}
