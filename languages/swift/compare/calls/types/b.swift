class Root {
  func change() {}
}

class First: Root {
  class Root {
    func change() {}
  }
  func use() { change() }
}

class Second: Holder.Root {
  func use() { change() }
}

class Holder {
  class Root {
    func change() {}
  }
  class Third: Root {
    func use() { change() }
  }
}

class Heir: Holder {
  class Fourth: Root {
    func use() { change() }
  }
  func use(root: Root) { root.change() }
}

func change() {}

func use(first: First, second: Second, third: Holder.Third, fourth: Heir.Fourth) {
  first.change()
  second.change()
  third.change()
  fourth.change()
}

class Shelf {
  struct Item { func change() {} }
}

class Table {
  typealias Item = Shelf.Item
  struct Shelf { struct Item { func change() {} } }
  func use(item: Shelf.Item) { item.change() }
}

func use(item: Shelf.Item, other: Table.Item, inner: Table.Shelf.Item) {
  item.change()
  other.change()
  inner.change()
}
