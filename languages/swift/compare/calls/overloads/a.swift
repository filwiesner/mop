func show() {}
func show(_ a: Int) {}
func show(_ a: String) {}
func show(_ a: Any) {}
func show(at a: Int, b: String = "") {}
func show(_ a: Int, then: () -> Void) {}
func show(all: Bool...) {}

func optional(_ a: Int = 1) {}
func optional() {}

func wide(_ a: Any) {}
func wide<T>(_ a: T) {}
func wide<T: Equatable>(_ a: T) {}

func give() -> Int { 1 }
func give() -> String { "" }

struct Stop {}
struct Route {}
func open(_ a: Stop) {}
func open(_ a: Route) {}

func use(text: String, count: Int, other: Any, stop: Stop) {
  show()
  show(1)
  show("a")
  show(text)
  show(count)
  show(other)
  show(at: 1)
  show(at: 1, b: "a")
  show(1) { }
  show(all: true, false)
  show(2.5)
  optional()
  optional(1)
  wide(1)
  wide(other)
  let number: Int = give()
  let string: String = give()
  _ = (number, string)
  open(stop)
  open(Route())
}
