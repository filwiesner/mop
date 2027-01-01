final class Row {
  func edit() {}
  func make() -> Row? { nil }
  var next: Row?

  func go() {
    next.edit()
    next?.edit()
  }
}

extension Optional {
  func edit() {}
}

extension Optional where Wrapped == Row {
  func draw() {}
}

extension Row {
  func draw() {}
}

func use(row: Row, none: Row?, forced: Row!) {
  row.edit()
  none.edit()
  none?.edit()
  none!.edit()
  none.draw()
  none?.draw()
  row.make().edit()
  row.make()?.edit()
  forced.draw()
  guard let none else { return }
  none.edit()
}

func bound(none: Row?) {
  if let none { none.edit() }
  if let row = none { row.edit() }
  let other = none
  other.edit()
}
