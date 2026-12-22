-- Your settings. Loaded last, so anything here overrides the theme. Updates never touch this file.
-- Keybinds are easier to change in Settings -> Keyboard shortcuts (Super+comma).

hl.config({
	input = {
		kb_layout = "@KB_LAYOUT@",
		kb_options = "@KB_OPTIONS@",
		-- follow_mouse = 1, -- focus follows the cursor instead of a click
	},
	-- general = { layout = "dwindle" }, -- classic tiling instead of the strip
})

-- Monitor: names come from `hyprctl monitors`. Also available in Settings -> Displays.
-- hl.monitor({ output = "DP-1", mode = "2560x1440@144", position = "0x0", scale = 1 })

-- Autostart
-- hl.on("hyprland.start", function() hl.exec_cmd("telegram-desktop -startintray") end)

-- Another terminal or browser for Super+T and Super+B
-- hl.env("TERMINAL", "kitty")
-- hl.env("BROWSER", "chromium")
