-- Rex per-account configuration entry point.
require("keys")
require("theme")

-- Match the Herdr Ctrl+A prefix and core pane controls.
local prefix = "ctrl+a"

rex.bind(prefix..">[Backslash]", "pane.split.right")
rex.bind(prefix..">[Minus]", "pane.split.down")
rex.bind(prefix..">c", "client.tab.new")
rex.bind(prefix..">n", "client.tab.next")
rex.bind(prefix..">p", "client.tab.previous")
rex.bind(prefix..">shift+t", "client.tab.rename")
rex.bind(prefix..">shift+x", "client.tab.close")
rex.bind(prefix..">s", "client.settings")
rex.bind(prefix..">shift+[Slash]", "client.palette.toggle")
rex.bind(prefix..">ctrl+r", "client.config.reload")
rex.bind(prefix..">ctrl+a", "pane.send_key", { key = "ctrl+a" })
rex.bind(prefix..">r", "client.mode.enter", { name = "resize" })

rex.mode("resize", { exclusive = true })
rex.bind("resize/left", "pane.resize", { direction = "left" })
rex.bind("resize/down", "pane.resize", { direction = "down" })
rex.bind("resize/up", "pane.resize", { direction = "up" })
rex.bind("resize/right", "pane.resize", { direction = "right" })
rex.bind("resize/shift+left", "pane.resize", { direction = "left", amount = 15 })
rex.bind("resize/shift+down", "pane.resize", { direction = "down", amount = 15 })
rex.bind("resize/shift+up", "pane.resize", { direction = "up", amount = 15 })
rex.bind("resize/shift+right", "pane.resize", { direction = "right", amount = 15 })
rex.bind("resize/escape", "client.mode.exit")
rex.bind("resize/enter", "client.mode.exit")
