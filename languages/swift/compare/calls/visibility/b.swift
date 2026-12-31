private func mine() {}

class Base {
  private func kept() {}
  func start() { mine(); helper(); kept() }
}

private extension Base {
  func shared() {}
  internal func loose() {}
}

extension Base {
  func reach() { shared() }
}
