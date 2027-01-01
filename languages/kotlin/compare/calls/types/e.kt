package e

import d.Plugin
import d.Plugin.Name

class Last : Plugin {
    fun use(name: Name) = name.change()
}
