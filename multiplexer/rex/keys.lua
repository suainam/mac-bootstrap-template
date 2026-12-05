-- Ghostty's tab and font shortcuts stay familiar.
rex.bind("cmd+t", "client.tab.new")
rex.bind("cmd+w", "client.tab.close")
rex.bind("cmd+=", "client.font.increase")
rex.bind("cmd+-", "client.font.decrease")

rex.bind("ctrl+a>\\", "pane.split.right")
rex.bind("ctrl+a>-", "pane.split.down")
rex.bind("ctrl+a>left", "pane.focus.left")
rex.bind("ctrl+a>right", "pane.focus.right")
rex.bind("ctrl+a>up", "pane.focus.up")
rex.bind("ctrl+a>down", "pane.focus.down")
rex.bind("ctrl+a>h", "pane.focus.left")
rex.bind("ctrl+a>i", "pane.focus.up")
rex.bind("ctrl+a>j", "pane.focus.down")
rex.bind("ctrl+a>k", "pane.focus.up")
rex.bind("ctrl+a>l", "pane.focus.right")

rex.action {
    name = "cycle_tab",
    title = "Cycle Tab",
    args = { previous = "boolean?" },
    run = function(ctx, args)
        local method = args.previous and "session.focus_previous_window" or "session.focus_next_window"
        local _, err = rex.call(method, { session_id = ctx.session_id, wrap = true })
        if err then error(err, 0) end
    end,
}
rex.bind("ctrl+a>n", "cycle_tab")
rex.bind("ctrl+a>p", "cycle_tab", { previous = true })
rex.bind("ctrl+a>g", "pane.go_to")
rex.bind("ctrl+a>z", "pane.zoom")
rex.bind("ctrl+a>x", "pane.close")

rex.bind("cmd+c", "pane.copy")
rex.bind("cmd+v", "pane.paste")
rex.bind("ctrl+a>[", "pane.copy_mode.enter")
rex.bind("copy_mode/h", "pane.copy_mode.move", { to = "left" })
rex.bind("copy_mode/j", "pane.copy_mode.move", { to = "down" })
rex.bind("copy_mode/k", "pane.copy_mode.move", { to = "up" })
rex.bind("copy_mode/l", "pane.copy_mode.move", { to = "right" })
rex.bind("copy_mode/v", "pane.copy_mode.select", { mode = "character" })
rex.bind("copy_mode/shift+v", "pane.copy_mode.select", { mode = "line" })
rex.bind("copy_mode/y", "pane.copy_mode.yank")
rex.bind("copy_mode/escape", "pane.copy_mode.exit")
rex.bind("copy_mode/q", "pane.copy_mode.exit")
