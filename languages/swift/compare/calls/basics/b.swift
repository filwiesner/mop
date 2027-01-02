protocol Words {}

struct Decimal: Words {}

struct Float {}

func make() -> Decimal { Decimal() }
func float() -> Float { Float() }

struct Holder {
  struct Double {}
  func pick(_ x: Double) {}
  func pick(_ x: Int) {}
  func go(x: Double) { pick(x) }
}
