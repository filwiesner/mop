func edit() {}
func act() {}
func next() {}

struct Editor {
  let model: Model
  let act = { }
  func edit() {}

  func go(next: () -> Void) {
    edit()
    act()
    next()
    model.edit()
  }

  func local() {
    edit()
    func edit() {}
    edit()
    [1].forEach { _ in edit() }
  }

  struct Nested {
    func act() {}
    func go() { act() }
  }
}

struct Model {
  func edit() {}
}

func use(model: Editor, models: [Model]) {
  model.edit()
  let before = model
  before.edit()
  do {
    let model = Model()
    model.edit()
  }
  models.forEach { model in model.edit() }
  for model in models {
    model.edit()
  }
  if let model = models.first {
    model.edit()
  }
  edit()
  let any: Any = model
  if let editor = any as? Model { editor.edit() }
}
