extension Row {
  func style() {}
  func nested() { self.style() }
  func same() -> Row { self }
  static func make() -> Row { Row() }
}

extension String {
  func shout() {}
}

extension Int {
  func shout() {}
}

extension Array where Element == Int {
  func total() {}
}

extension Array where Element == String {
  func total() {}
}
