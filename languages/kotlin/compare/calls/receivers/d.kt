package receivers.unclear

class Logger {
    fun log(id: Int): Boolean = false
}

fun Logger.log(text: String): String = text

fun message(): String = "hello"

fun run(logger: Logger) {
    val text = message()
    val result: String = logger.log(text)
    val literal: String = logger.log("hello")
    val inline: String = logger.log(message())
}

class Page {
    fun load(x: Int): Boolean = true
    val item: String = load("test")
    val text = message()
    val other: String = load(text)

    inner class In {
        fun load(x: Long): Boolean = true
        val item: String = load(text)
    }
}

fun Page.load(x: String): String = x
