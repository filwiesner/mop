func act() {}
func above() {}
func wide(_ a: String) {}

class Outer: Above {
  func edit() {}
  static func act() {}
  func wide(_ a: Int) {}

  struct Inner {
    func edit() {}
    func go() {
      edit()
      act()
    }
  }

  func go() {
    func wide(_ a: Bool) {}
    wide(true)
    edit()
    above()
    self.wide(1)
    Self.act()
    Outer.act()
    Outer.Kind.one.act()
  }

  static func go2() {
    act()
    above2()
  }

  enum Kind {
    case one
    func act() {}
    func go() { act() }
    static func go2() { act() }
    static func act() {}
  }
}

extension Outer.Inner {
  func more() {
    edit()
    act()
  }
}

func above2() {}

class Above {
  func above() {}
}

protocol Shape {
  associatedtype Part: Piece
  var part: Part { get }
}

protocol Piece {
  func cut()
}

extension Shape {
  func go() { part.cut(); trim() }
  func trim() {}
}

extension Shape where Part == Slice {
  func trim() {}
  func go2() { trim(); part.cut() }
}

struct Slice: Piece {
  func cut() {}
}

func generic<T: Shape>(_ a: T, b: some Shape, c: any Piece) {
  a.trim()
  b.trim()
  c.cut()
}
