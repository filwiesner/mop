struct State {
  func edit() {}
}

struct Other {
  func edit() {}
}

class Base {
  struct State {
    func edit() {}
  }
  func make() -> State { State() }
}

protocol Holding {
  associatedtype Part: Editing
  typealias Extra = Other
}

protocol Editing {
  func edit()
}

struct Part {
  func edit() {}
}

struct Extra {
  func edit() {}
}

struct Own {
  func edit() {}
}

final class Panel: Base, Holding {
  typealias Part = Chosen
  struct Own {
    func edit() {}
  }
  func use(state: State, part: Part, extra: Extra, own: Own) {
    state.edit()
    part.edit()
    extra.edit()
    own.edit()
    let made = State()
    made.edit()
    let other = make()
    other.edit()
  }
}

struct Chosen: Editing {
  func edit() {}
}

extension Holding {
  func use(part: Part, extra: Extra) {
    part.edit()
    extra.edit()
  }
}

func use(state: State, part: Part, extra: Extra, own: Own, inner: Panel.Own, base: Base.State) {
  state.edit()
  part.edit()
  extra.edit()
  own.edit()
  inner.edit()
  base.edit()
}

func generic<State: Editing>(state: State) {
  state.edit()
}

struct Boxed<Own: Editing> {
  let own: Own
  func use() { own.edit() }
}

extension Boxed {
  func more(own: Own) { own.edit() }
}

func local() {
  struct State {
    func edit() {}
    func go() { edit() }
  }
  let state = State()
  state.edit()
  State().edit()
}

extension Panel {
  func more(state: State, own: Own) {
    state.edit()
    own.edit()
  }
}
