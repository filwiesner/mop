package a

class Modèle {
    fun edit() = 1
    fun éditer() = 2
    fun use() {
        éditer()
        this.éditer()
        /* é */ edit()
    }
}

class Panneau : Socle() {
    val été = Modèle()
    fun use(ü: Modèle?) {
        été.edit()
        this.été.edit()
        ü?.edit()
        ü!!.éditer()
        ouvrir("é")
        ouvrir(1)
    }
}

open class Socle {
    fun ouvrir(été: String) = 3
    fun ouvrir(été: Int = 1, `日本 語`: Int = 2) = 4
}

fun Modèle.étendu() = 5
fun `a é`() = 6
fun 日本() = 7
typealias Été = Modèle

fun use(café: Modèle, 日: Modèle, été: Été, liste: List<Modèle>) {
    café.edit()
    café?.edit()
    日.edit()
    日.étendu()
    été.edit()
    `a é`()
    日本()
    val copié = café; copié.edit()
    liste.forEach { é -> é.edit() }
    for (é in liste) é.edit()
    val é: Any = café
    if (é is Modèle) é.edit()
    when (é) { is Modèle -> é.edit() }
    run { café.edit() }
}
