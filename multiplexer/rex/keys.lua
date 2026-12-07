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
local terminal = "com.superlogical.terminal"

local function current_directory()
    local reported = rex.block.call(terminal, "pwd", {})
    local path = reported and reported.pwd
    if not path or path == "" then
        local process = rex.block.call(terminal, "process", {})
        path = process and process.foreground and process.foreground.cwd
    end
    if not path or path == "" then
        error("Rex could not determine the current block's working directory", 0)
    end
    path = path:gsub("^file://[^/]*", "")
    path = path:gsub("%%(%x%x)", function(hex)
        return string.char(tonumber(hex, 16))
    end)
    return path
end

local function open_in_split(ctx, label, initial_input)
    local _, err = rex.session.new_split {
        anchor_id = ctx.block_id,
        direction = "horizontal",
        side = "after",
        focus = true,
        layout = rex.layout.block {
            flavor = terminal .. ".shell",
            options = {
                cwd = current_directory(),
                initial_input = initial_input,
            },
            label = label,
        },
    }
    if err then error(err, 0) end
end

rex.action {
    name = "open_yazi_split",
    title = "Open Yazi in Split",
    run = function(ctx)
        open_in_split(ctx, "yazi", "yazi\n")
    end,
}
rex.action {
    name = "open_nvim_split",
    title = "Open Neovim in Split",
    run = function(ctx)
        open_in_split(ctx, "nvim", "nvim .\n")
    end,
}
rex.bind("ctrl+a>y", "open_yazi_split")
rex.bind("ctrl+a>e", "open_nvim_split")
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
