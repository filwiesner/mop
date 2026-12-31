struct Editor {
  func edit() {}
  static func create() {}
}

struct Outer {
  typealias Part = Editor
  func make() -> Part { Editor() }
  func go(part: Part) {
    part.edit()
    make()
  }
}

extension Row {
  func more() { edit() }
}
