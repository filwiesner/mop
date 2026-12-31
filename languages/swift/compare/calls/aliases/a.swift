typealias Row = Editor
typealias Handler = () -> Void

func use(row: Row, handler: Handler, outer: Outer, inner: Outer.Part) {
  row.edit()
  handler()
  outer.make().edit()
  inner.edit()
  Row.create()
}

func edit() {}
