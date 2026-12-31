class Panel: Base, Showing {
  func show(_ x: Any) {}
  func fits(_ x: Int = 1) {}
  override func open(_ x: String) {}
  func shown() {}
  func asked(_ x: Panel.Stop) {}
  struct Stop {}

  func draw(stop: Stop) {
    show("hello")
    show(1)
    self.show("hello")
    fits()
    open("a")
    super.open("a")
    inherited()
    far(1)
    shown()
    defaulted()
    asked(stop)
    label(1)
    label(x: 1)
    replaced()
    let text: String = give()
    _ = text
  }

  func label(x: Int) {}
  func replaced() {}
  func give() -> Int { 1 }

  class Nested {
    func draw() { hidden() }
  }
}

func hidden() {}

func use(panel: Panel, base: Base, showing: Showing, both: Both, one: One) {
  panel.show("hello")
  panel.open("a")
  panel.inherited()
  panel.shown()
  base.open("a")
  showing.shown()
  showing.defaulted()
  both.common()
  one.common()
  one.show(1)
  Panel().far(2)
}
