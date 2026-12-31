@discardableResult
func build(_ block: () -> Void) -> Int {
  block()
  return 1
}
