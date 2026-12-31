struct Plain {
  func edit() {}
}

typealias  Spaced = Plain
typealias	Tabbed = Plain
typealias /* why */ Noted = Plain
typealias // why
  Lined = Plain
fileprivate typealias `Ticked` = Plain

enum Space {
  typealias  Inside = Plain
}

extension Spaced { func first() { edit() } }
extension Tabbed { func second() { edit() } }
extension Noted { func third() { edit() } }
extension Lined { func fourth() { edit() } }
extension Ticked { fileprivate func fifth() { edit() } }
extension Space.Inside { func sixth() { edit() } }

fileprivate func use(a: Spaced, b: Tabbed, c: Noted, d: Lined, e: Ticked, f: Space.Inside, plain: Plain) {
  a.edit()
  b.edit()
  c.edit()
  d.edit()
  e.edit()
  f.edit()
  plain.first()
  a.second()
}
