class Base: Root {
  func show(_ x: String) {}
  func fits() {}
  func open(_ x: String) {}
  func inherited() {}
  func label(_ x: Int) {}
}

class Root {
  func far(_ x: Int) {}
}

protocol Showing {
  func shown()
  func asked(_ x: Panel.Stop)
}

extension Showing {
  func defaulted() {}
  func replaced() {}
}

protocol First {}
protocol Second: First {}
extension First {
  func common() {}
  func show(_ x: Int) {}
}
extension Second {
  func common() {}
  func show(_ x: Any) {}
}
struct Both: First, Second {}
struct One: Second {}

extension Base {
  func give() -> String { "" }
}
