--- xlsx-preview: preview .xlsx/.xlsm as an aligned text table.
---
--- Uses /usr/bin/python3 (stdlib only) instead of DuckDB: the corporate DLP
--- agent (CorpLink EDLP / %TSD-Header-###% container) only hands decrypted
--- bytes to whitelisted processes, and Python is whitelisted while GDAL is not.
local M = {}

local function script_path()
	local config = os.getenv("YAZI_CONFIG_HOME")
	if not config or config == "" then
		config = (os.getenv("HOME") or "") .. "/.config/yazi"
	end
	return config .. "/plugins/xlsx-preview.yazi/xlsx_preview.py"
end

function M:peek(job)
	local offset = math.max(0, (job.skip or 0))
	local child, err = Command("/usr/bin/python3")
		:arg(script_path())
		:arg(tostring(job.file.url))
		:arg(tostring(offset))
		:stdout(Command.PIPED)
		:stderr(Command.PIPED)
		:spawn()
	if not child then
		return ya.preview_widget(job, { ui.Text.parse("xlsx preview: " .. tostring(err)):area(job.area) })
	end
	local output, wait_err = child:wait_with_output()
	local text = output and (output.stdout or "") or ""
	if text == "" and output and output.stderr and output.stderr ~= "" then
		text = "xlsx preview: " .. output.stderr
	end
	if text == "" and wait_err then
		text = "xlsx preview: " .. tostring(wait_err)
	end
	ya.preview_widget(job, { ui.Text.parse(text ~= "" and text or "xlsx: no preview"):area(job.area) })
end

function M:seek(job)
	local new_skip = math.max(0, (cx.active.preview.skip or 0) + (job.units or 0))
	ya.emit("peek", { new_skip, only_if = job.file.url })
end

return M
