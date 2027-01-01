private func mine() {}
func open() {}

class Model: Base {
  private func own() {}
  func go() {
    own()
    mine()
    open()
    shared()
    loose()
    kept()
  }
  class Part {
    func go(model: Model) { model.own() }
  }
}

extension Model {
  func more() { own() }
}

class Near {
  private func close() {}
  fileprivate func filed() {}
}

class Nearer: Near {
  func go() {
    close()
    filed()
  }
}

func close() {}
func filed() {}
func kept() {}

func use(base: Base) {
  base.loose()
  helper()
}

func helper() {}
