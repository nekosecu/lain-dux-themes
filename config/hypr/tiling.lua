-- Windows live on an endless strip. Loaded after the DMS files.
--
--   horizontal = windows on the strip   (left / right)
--   vertical   = workspaces             (up / down)
--
-- The same rule for arrows, wheel and gestures. Keybinds: dms/binds-user.lua

hl.config({
    general = { layout = "scrolling" },
    scrolling = {
        direction = "right",
        column_width = 0.5,
        explicit_column_widths = "0.333, 0.5, 0.667, 1.0",
        fullscreen_on_one_column = true,
        focus_fit_method = 1, -- the focused window slides fully into view, the strip does not jump to the center
        follow_min_visible = 0, -- also when the dock, a link or a notification focused it (default threshold is 0.4)
        wrap_focus = false,
        wrap_swapcol = false,
    },
    gestures = {
        scrolling = { move_snap_to_grid = true },
        workspace_swipe_use_r = true,
    },
    binds = {
        scroll_event_delay = 180, -- one wheel notch = one step
        drag_threshold = 8,       -- Super+click does not move a window by accident
        movefocus_cycles_fullscreen = true, -- otherwise a maximized window traps the focus
    },
    cursor = {
        no_warps = true, -- the cursor stays where it is instead of jumping to the window center
    },
    misc = {
        focus_on_activate = true, -- links and notifications bring their window into view
    },
})

-- Workspaces are stacked vertically, so they animate vertically.
for _, leaf in ipairs({ "workspaces", "workspacesIn", "workspacesOut" }) do
    hl.animation({ leaf = leaf, enabled = true, speed = 3.5, bezier = "dms_open", style = "slidevert" })
end

-- Starting width: two thirds for wide apps, half for the rest.
hl.window_rule({
    match = { class = "^(firefox|chromium|discord|steam)$" },
    scrolling_width = 0.667,
})

-- Dialogs and small tools open centered instead of taking a column.
local dialogs = {
    { class = "^(xdg-desktop-portal-gtk|xdg-desktop-portal-kde|org\\.freedesktop\\.impl\\.portal\\..*)$" },
    { class = "^(org\\.kde\\.polkit-kde-authentication-agent-1|hyprpolkitagent|org\\.hyprland\\..*)$" },
    { class = "^hyprland-share-picker$" },
    { class = "^(org\\.kde\\.kcalc|org\\.pulseaudio\\.pavucontrol|org\\.kde\\.ark|org\\.kde\\.kdialog)$" },
    { class = "^(steam)$", title = "^(Friends List|Steam Settings|Настройки Steam|Список друзей)$" },
    { title = "^(Open File|Open Folder|Save File|Save As|Открыть файл|Открыть папку|Сохранить как|Сохранить файл)( .*)?$" },
}
for _, match in ipairs(dialogs) do
    hl.window_rule({ match = match, float = true, center = true })
end
hl.window_rule({
    match = { title = "^(Picture-in-Picture|Картинка в картинке)$" },
    float = true,
    pin = true,
})

-- Touchpad
hl.gesture({ fingers = 3, direction = "horizontal", action = "unset" })
hl.gesture({ fingers = 3, direction = "horizontal", action = "scroll_move" })
hl.gesture({ fingers = 3, direction = "vertical", action = "workspace" })
hl.gesture({ fingers = 4, direction = "up", action = function()
    hl.exec_cmd("dms ipc call hypr toggleOverview")
end })
hl.gesture({ fingers = 4, direction = "down", action = function()
    hl.dispatch(hl.dsp.window.fullscreen({ mode = "maximized", action = "toggle" }))
end })

-- Dux reloads this config on start but does not re-check whether the dock covers a window. Remind it.
-- Only on reload: before the compositor is up there are no monitors yet, and a timer there crashes Hyprland.
if hl.dsp.event and #hl.get_monitors() > 0 then
    for _, delay in ipairs({ 2000, 6000 }) do
        hl.timer(function()
            hl.dispatch(hl.dsp.event("dms:geometry"))
        end, { timeout = delay, type = "oneshot" })
    end
end
