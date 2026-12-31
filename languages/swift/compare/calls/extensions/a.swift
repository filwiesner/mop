struct Row {
  func edit() {}
  func draw() {
    edit()
    style()
    outside(1)
    nested()
  }
  func outside(_ a: Int) {}
}

func style() {}
func outside() {}

func use(row: Row, none: Row?, name: String, numbers: [Int], names: [String]) {
  row.edit()
  row.style()
  none?.style()
  none!.nested()
  name.shout()
  name.uppercased()
  2.shout()
  numbers.total()
  names.total()
  row.same().edit()
  Row.make()
  Row.make().edit()
}
