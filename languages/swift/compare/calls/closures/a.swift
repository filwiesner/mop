final class Panel {
  var onDraw: (() -> Void)?
  let model = Model()

  func draw() {}

  func go(models: [Model]) {
    onDraw = { [weak self] in self?.draw() }
    onDraw = { [weak self] in
      guard let self else { return }
      self.draw()
      draw()
    }
    models.forEach { $0.draw() }
    models.forEach { m in m.draw() }
    models.forEach { _ in draw() }
    build { draw() }
    build { model.draw() }
    onDraw?()
  }
}

struct Model {
  func draw() {}
}
