struct Modèle {
  func edit() {}
  func éditer() {}
  func use() {
    éditer()
    self.éditer()
    /* é */ edit()
  }
}

class Socle {
  func ouvrir(_ été: String) {}
  func ouvrir(é été: Int) {}
}

class Panneau: Socle {
  let été = Modèle()
  func use(ü: Modèle?) {
    été.edit()
    self.été.edit()
    ü?.edit()
    ü!.éditer()
    ouvrir("é")
    ouvrir(é: 1)
  }
}

extension Modèle {
  func étendu() {}
}

func 日本() {}
func `é`() {}
typealias  Été = Modèle
extension Été { func alias() { edit() } }
func edit() {}

func use(café: Modèle, 日: Modèle, été: Été, liste: [Modèle], 👍: Modèle) {
  café.edit()
  日.edit()
  日.étendu()
  été.edit()
  👍.edit()
  日本()
  `é`()
  let copié = café; copié.edit()
  liste.forEach { é in é.edit() }
  for é in liste { é.edit() }
  if let é = liste.first { é.edit() }
  "é".é()
}

extension String {
  func é() {}
}
