func convert(_ x: Int) -> Bool { true }
func convert(_ x: Words) -> String { "" }

func own(_ x: Float) -> Bool { true }
func own(_ x: String) -> String { "" }

func plain(_ x: Int) -> Bool { true }
func plain(_ x: String) -> String { "" }

func nested(_ x: Holder.Double) -> Bool { true }
func nested(_ x: String) -> String { "" }

func go(nest: Holder.Double) {
  let a = make()
  convert(a)
  convert(1)
  let b = float()
  own(b)
  own("")
  plain(1)
  plain("")
  nested(nest)
  nested("")
}
