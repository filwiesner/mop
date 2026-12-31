import Foundation

class Bottom {
  func show(_ x: String) {}
  func both(_ x: String) {}
  func early(_ x: String = "") {}
}

class Middle: Bottom {
  func show(_ x: Any) {}
  func both(_ x: Any) {}
  func early(_ x: Any) {}
}

class Child: Middle {
  override func show(_ x: Any) {}
  override func both(_ x: Any) {}
  override func early(_ x: Any) {}

  func test() {
    show("hello")
    show(1)
    both("hello")
    both(1)
    early()
    early(1)
  }
}

class Each: Middle {
  override func both(_ x: String) {}
  override func both(_ x: Any) {}

  func test() {
    both("hello")
    both(1)
  }
}

class Taking<T> {
  func take(_ x: T) {}
}

class Passing<T>: Taking<T> {
  override func take(_ x: T) {}
}

class Text: Passing<String> {
  override func take(_ x: String) {}
  func test() { take("hello") }
}

// What it overrides is in a library.
class Words: NSObject {
  func isEqual(_ x: String) {}
}

class Lines: Words {
  override func isEqual(_ x: Any?) -> Bool { true }
  func test() {
    isEqual("hello")
  }
}

func use(child: Child, each: Each, text: Text) {
  child.show("hello")
  child.show(1)
  each.both("hello")
  text.take("hello")
}

class Route: NSObject {
  class Stop {}
  func ride(_ stop: Stop) {}
}

class Rider: Route {
  override func ride(_ stop: Route.Stop) {}
  func test(stop: Route.Stop) { ride(stop) }
}
