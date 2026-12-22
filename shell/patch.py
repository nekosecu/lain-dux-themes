#!/usr/bin/env python3
"""Wired Inverse patches for the Dux Shell UI: patch.py <UI directory>

Every block after a "#@ name" line is applied on its own. If a Dux update changed the code and a
block no longer fits, only that block is rolled back and the rest of the theme keeps working.
Exit code: 0 if at least one block was applied, 1 if none.
"""
import sys
from pathlib import Path

root = Path(sys.argv[1])


def main():
    source = Path(__file__).read_text()
    blocks = source.split("\n#@ ")[1:]
    write_text = Path.write_text
    applied, skipped = [], []
    for block in blocks:
        name, code = block.split("\n", 1)
        originals = {}

        def tracked(path, text, *args, **kwargs):
            if path not in originals:
                originals[path] = path.read_text() if path.exists() else None
            return write_text(path, text, *args, **kwargs)

        Path.write_text = tracked
        try:
            exec(compile(code, f"patch:{name}", "exec"), {"root": root, "Path": Path})
            applied.append(name)
        except (AssertionError, OSError) as error:
            for path, text in originals.items():
                if text is None:
                    path.unlink(missing_ok=True)
                else:
                    write_text(path, text)
            skipped.append(f"{name}: {error}")
        finally:
            Path.write_text = write_text
    write_text(root / ".wired-report", "".join(f"ok {n}\n" for n in applied) + "".join(f"skip {s}\n" for s in skipped))
    print("dms-wired: applied", len(applied), "of", len(blocks), *(f"\n  skipped {s}" for s in skipped))
    return 0 if applied else 1


if __name__ == "__main__":
    sys.exit(main())

#@ sysmon-graph-only-cpu
# Patch 1a: SystemMonitor.qml — forward per-metric m.graph as showGraph
p_sm = root / "Modules/DBar/Widgets/SystemMonitor.qml"
t = p_sm.read_text()
old = 'plain: style === "graph" && !!m.mount && v.id === "space",'
new = 'plain: style === "graph" && !!m.mount && v.id === "space",\n                showGraph: m.graph === true,'
assert old in t, "SystemMonitor.qml target not found"
p_sm.write_text(t.replace(old, new, 1))

# Patch 1b: SysmonBarItem.qml — bronze icons in graph mode + per-metric sparkline visibility
p_bi = root / "Modules/DBar/Widgets/SysmonBarItem.qml"
t = p_bi.read_text()
old_icon = 'color: root.value.main || root.value.level > 0 ? root.tone : Theme.surfaceVariantText'
new_icon = 'color: root.value.level > 0 ? root.tone : (root.value.main ? (root.style === "graph" ? Theme.secondary : root.tone) : Theme.surfaceVariantText)'
old_graph = 'visible: root.glyph && root.style === "graph"'
new_graph = 'visible: root.glyph && root.style === "graph" && (root.value.showGraph !== false)'
assert old_icon in t and old_graph in t, "SysmonBarItem.qml target not found"
t = t.replace(old_icon, new_icon, 1).replace(old_graph, new_graph, 1)
p_bi.write_text(t)

# Patch 2: CpuPane.qml + ProcessListMetrics.qml — symmetric 6x2 grid for 12-thread CPUs & open Per thread by default
p_cpu = root / "Modules/ProcessList/CpuPane.qml"
t = p_cpu.read_text()
old_col = 'const most = ProcessListMetrics.threadMaxColumns;\n                if (!root.compactGrid)'
new_col = 'const most = ProcessListMetrics.threadMaxColumns;\n                if (count === 12 || count === 18) return 6;\n                if (count === 10) return 5;\n                if (!root.compactGrid)'
assert old_col in t, "CpuPane.qml target not found"
p_cpu.write_text(t.replace(old_col, new_col, 1))

p_pm = root / "Modules/ProcessList/ProcessListMetrics.qml"
t = p_pm.read_text()
old_pt = 'property bool cpuPerThread: false'
new_pt = 'property bool cpuPerThread: true'
if old_pt in t:
    t = t.replace(old_pt, new_pt, 1)
t = t.replace('readonly property real deviceChartHeight: Theme.listItemHeight * 2.5', 'readonly property real deviceChartHeight: Theme.listItemHeight * 1.45', 1)
t = t.replace('readonly property int deviceStatRows: 3', 'readonly property int deviceStatRows: 2', 1)
p_pm.write_text(t)

#@ sysmon-compact
# Patch 6: Compact ProcessListPopout width (~520px matching Dash 4-col) & tighter SysmonDeviceContent top processes (3 compact rows)
p_plp = root / "Modules/ProcessList/ProcessListPopout.qml"
t = p_plp.read_text()
old_ww = 'readonly property real wideWidth: Math.round(Theme.fontSizeMedium * 46)'
new_ww = 'readonly property real wideWidth: 528'
assert old_ww in t, "ProcessListPopout.qml target not found"
p_plp.write_text(t.replace(old_ww, new_ww, 1))

p_sdc = root / "Modules/ProcessList/SysmonDeviceContent.qml"
t = p_sdc.read_text()
old_pr = 'readonly property int processRows: 4\n    readonly property real processRowHeight: Theme.buttonHeightS'
new_pr = 'readonly property int processRows: 3\n    readonly property real processRowHeight: Theme.buttonHeightXS'
assert old_pr in t, "SysmonDeviceContent.qml target not found"
p_sdc.write_text(t.replace(old_pr, new_pr, 1))

#@ dock-radius
# DockBody.qml: 3px rounding on the floating dock, same as the bar segments
p_dock = root / "Modules/Dock/DockBody.qml"
t = p_dock.read_text()
old_dr = 'readonly property real surfaceRadius: config.mode === "taskbar" ? (usesConnectedFrameChrome ? Theme.connectedSurfaceRadius : 0) : Theme.windowRadius'
new_dr = 'readonly property real surfaceRadius: config.mode === "taskbar" ? (usesConnectedFrameChrome ? Theme.connectedSurfaceRadius : 0) : Math.max(Theme.windowRadius, 3)'
assert old_dr in t, "DockBody.qml target not found"
p_dock.write_text(t.replace(old_dr, new_dr, 1))

#@ focused-window-card
# Patch 4: HyprlandService.qml — add toggleFloat / toggleFullscreen helpers for FocusedWindowContextMenu
p_hs = root / "Services/HyprlandService.qml"
t = p_hs.read_text()
old_cw = '''    function closeWindow(windowAddress) {
        if (!luaConfigActive)
            return;
        const selector = windowSelector(windowAddress);
        if (!selector)
            return;
        Hyprland.dispatch(`hl.dsp.window.close({ window = ${luaString(selector)} })`);
    }'''
new_cw = old_cw + '''

    function toggleFloat(windowAddress) {
        if (!luaConfigActive)
            return;
        const selector = windowSelector(windowAddress);
        if (!selector)
            return;
        Hyprland.dispatch(`hl.dsp.window.float({ action = "toggle", window = ${luaString(selector)} })`);
    }

    function toggleFullscreen(windowAddress, mode) {
        if (!luaConfigActive)
            return;
        const selector = windowSelector(windowAddress);
        if (!selector)
            return;
        const m = mode === "fullscreen" ? "fullscreen" : "maximized";
        Hyprland.dispatch(`hl.dsp.window.fullscreen({ mode = ${luaString(m)}, action = "toggle", window = ${luaString(selector)} })`);
    }'''
assert old_cw in t, "HyprlandService.qml target not found"
p_hs.write_text(t.replace(old_cw, new_cw, 1))

# Patch 5: FocusedWindowContextMenu.qml — compact, high-utility Wired Inverse window control card
p_fw = root / "Modules/DBar/Widgets/FocusedWindowContextMenu.qml"
p_fw.write_text(r'''import QtQuick
import Quickshell
import Quickshell.Widgets
import qs.Common
import qs.Modules.DBar
import qs.Modules.ProcessList
import qs.Services
import qs.DCommon.Widgets
import qs.Widgets

DPopout {
    id: root

    property var currentWindow: null
    property int processId: 0

    readonly property string appId: currentWindow?.appId || ""
    readonly property string windowTitle: currentWindow?.title || ""
    readonly property string appName: appId ? Paths.getAppName(appId, DesktopEntries.heuristicLookup(Paths.moddedAppId(appId))) : I18n.tr("Unknown")
    readonly property int pid: processId
    readonly property string scratchpadName: CompositorService.windowScratchpadName(currentWindow)
    readonly property string hyprAddress: CompositorService.hyprlandAddressFor(currentWindow) || ""

    layerNamespace: "dms:focused-window-popout"
    popupWidth: 300
    popupHeight: contentLoader.item ? contentLoader.item.implicitHeight : 230
    triggerWidth: 40
    positioning: ""
    shouldBeVisible: false

    property var matchingRule: null
    readonly property bool hasMatchingRule: matchingRule !== null

    function testPattern(pattern, value) {
        if (!pattern)
            return true;
        try {
            return new RegExp(pattern).test(value || "");
        } catch (e) {
            return pattern === (value || "");
        }
    }

    function matchesCriteria(match, window) {
        if (!match || (!match.appId && !match.title))
            return false;
        return testPattern(match.appId, window.appId) && testPattern(match.title, window.title);
    }

    function findMatchingDmsRule(rules, window) {
        if (!rules || !window)
            return null;
        return rules.find(rule => {
            if (!(rule.source || "").includes("dms/windowrules") || [CompositorService.dmsFloatingRuleId, CompositorService.dmsOpaqueRuleId].includes(rule.id))
                return false;
            const matches = (rule.matches && rule.matches.length > 0) ? rule.matches : (rule.matchCriteria ? [rule.matchCriteria] : []);
            return matches.some(m => matchesCriteria(m, window));
        }) || null;
    }

    function checkMatchingRule() {
        if (!shouldBeVisible || !currentWindow || !CompositorService.supportsWindowRules) {
            matchingRule = null;
            return;
        }
        matchingRule = null;
        const targetWin = currentWindow;
        const compositor = CompositorService.compositor;
        Proc.runCommand("focused-window-rules", [Proc.dmsBin, "config", "windowrules", "list", compositor], (output, exitCode) => {
            if (exitCode !== 0 || targetWin !== currentWindow)
                return;
            try {
                const result = JSON.parse(output.trim());
                matchingRule = findMatchingDmsRule(result.rules, currentWindow);
            } catch (e) {
                matchingRule = null;
            }
        });
    }

    onShouldBeVisibleChanged: { if (shouldBeVisible) checkMatchingRule(); }
    onCurrentWindowChanged: { if (shouldBeVisible) checkMatchingRule(); }

    function copyValue(value) {
        if (!value)
            return;
        Quickshell.execDetached(["dms", "cl", "copy", value.toString()]);
        ToastService.showInfo(I18n.tr("Copied to clipboard"));
        close();
    }

    function closeWindow() {
        if (hyprAddress)
            HyprlandService.closeWindow(hyprAddress);
        else
            killWindow();
        close();
    }

    function killWindow() {
        if (pid > 0)
            Quickshell.execDetached(ProcessActions.treeArgv({ "pid": pid }, "CONT", "TERM"));
        close();
    }

    function openWindowRule() {
        if (!currentWindow || !PopoutService.windowRuleModalLoader)
            return;
        const targetRule = root.matchingRule;
        const targetWin = currentWindow;
        close();

        const loader = PopoutService.windowRuleModalLoader;
        loader.active = true;

        const openModal = () => {
            if (!loader.item)
                return;
            if (targetRule)
                loader.item.showEdit(targetRule);
            else
                loader.item.show(targetWin);
        };

        if (loader.item)
            openModal();
        else
            Qt.callLater(openModal);
    }

    onBackgroundClicked: close()

    content: Component {
        Rectangle {
            id: contentRoot
            implicitWidth: 300
            implicitHeight: contentColumn.implicitHeight + 20
            anchors.fill: parent
            color: "transparent"
            focus: true

            Keys.onEscapePressed: event => {
                root.close();
                event.accepted = true;
            }

            Column {
                id: contentColumn
                anchors.fill: parent
                anchors.margins: 12
                spacing: 8

                // Compact header: App Icon + App Name + clickable PID badge
                Item {
                    width: parent.width
                    height: 28

                    AppIcon {
                        id: headerIcon
                        appId: root.appId
                        window: root.currentWindow
                        iconSize: 22
                        anchors.left: parent.left
                        anchors.verticalCenter: parent.verticalCenter
                    }

                    StyledText {
                        anchors.left: headerIcon.right
                        anchors.leftMargin: 8
                        anchors.right: pidBadge.visible ? pidBadge.left : parent.right
                        anchors.rightMargin: 6
                        anchors.verticalCenter: parent.verticalCenter
                        text: root.appName
                        color: Theme.surfaceText
                        font.pixelSize: Theme.fontSizeMedium
                        font.weight: Theme.fontWeightMedium
                        elide: Text.ElideRight
                    }

                    Rectangle {
                        id: pidBadge
                        visible: root.pid > 0
                        anchors.right: parent.right
                        anchors.verticalCenter: parent.verticalCenter
                        height: 20
                        width: pidText.implicitWidth + 12
                        radius: Theme.cornerRadiusS
                        color: pidArea.containsMouse ? Theme.withAlpha(Theme.secondary, 0.22) : Theme.withAlpha(Theme.surfaceVariant, 0.7)
                        border.width: 1
                        border.color: pidArea.containsMouse ? Theme.secondary : Theme.outlineMedium

                        StyledText {
                            id: pidText
                            anchors.centerIn: parent
                            text: "PID " + root.pid
                            font.family: SettingsData.monoFontFamily
                            font.pixelSize: 10
                            color: pidArea.containsMouse ? Theme.secondary : Theme.surfaceVariantText
                        }

                        MouseArea {
                            id: pidArea
                            anchors.fill: parent
                            hoverEnabled: true
                            cursorShape: Qt.PointingHandCursor
                            onClicked: root.copyValue(root.pid.toString())
                        }
                    }
                }

                // Compact metadata surface (App ID + Title) with subtle hairline divider
                Rectangle {
                    width: parent.width
                    height: metaCol.implicitHeight
                    radius: Theme.cornerRadiusS
                    color: Theme.withAlpha(Theme.surfaceContainerLow, 0.9)
                    border.width: 1
                    border.color: Theme.outlineMedium

                    Column {
                        id: metaCol
                        width: parent.width

                        MetaRow {
                            width: parent.width
                            label: "ID"
                            value: root.appId || "—"
                            mono: true
                            enabled: !!root.appId
                            onClicked: root.copyValue(root.appId)
                        }

                        Rectangle {
                            width: parent.width - 16
                            anchors.horizontalCenter: parent.horizontalCenter
                            height: 1
                            color: Theme.withAlpha(Theme.outline, 0.24)
                        }

                        MetaRow {
                            width: parent.width
                            label: "Title"
                            value: root.windowTitle || I18n.tr("Untitled")
                            mono: false
                            enabled: !!root.windowTitle
                            onClicked: root.copyValue(root.windowTitle)
                        }
                    }
                }

                // Quick window geometry strip: Float | Max | Full
                Row {
                    visible: !!root.hyprAddress
                    width: parent.width
                    spacing: 6

                    readonly property real chipW: (width - spacing * 2) / 3

                    QuickChip {
                        width: parent.chipW
                        iconName: "picture_in_picture_alt"
                        label: "Float"
                        onClicked: { HyprlandService.toggleFloat(root.hyprAddress); root.close(); }
                    }

                    QuickChip {
                        width: parent.chipW
                        iconName: "open_in_full"
                        label: "Max"
                        onClicked: { HyprlandService.toggleFullscreen(root.hyprAddress, "maximized"); root.close(); }
                    }

                    QuickChip {
                        width: parent.chipW
                        iconName: "fullscreen"
                        label: "Full"
                        onClicked: { HyprlandService.toggleFullscreen(root.hyprAddress, "fullscreen"); root.close(); }
                    }
                }

                // Compact utility rows: Scratchpad & Window Rule
                Rectangle {
                    width: parent.width
                    height: utilCol.implicitHeight
                    visible: utilRepeater.count > 0
                    radius: Theme.cornerRadiusS
                    color: Theme.withAlpha(Theme.surfaceContainerLow, 0.9)
                    border.width: 1
                    border.color: Theme.outlineMedium

                    Column {
                        id: utilCol
                        width: parent.width

                        Repeater {
                            id: utilRepeater
                            model: {
                                const items = [];
                                if (root.scratchpadName !== "") {
                                    items.push({ icon: "outbox", text: I18n.tr("Restore from scratchpad"), run: () => { CompositorService.moveWindowOutOfSpecial(root.currentWindow); root.close(); } });
                                } else if (CompositorService.specialWorkspaceNames.length > 0) {
                                    const name = CompositorService.specialWorkspaceNames[0];
                                    items.push({ icon: "inbox", text: name === "special" ? I18n.tr("Send to scratchpad") : I18n.tr("Scratchpad: %1").arg(name), run: () => { CompositorService.moveWindowToSpecial(root.currentWindow, name); root.close(); } });
                                }
                                if (CompositorService.supportsWindowRules) {
                                    items.push({ isRule: true, run: () => root.openWindowRule() });
                                }
                                return items;
                            }

                            delegate: Item {
                                required property var modelData
                                required property int index
                                width: utilCol.width
                                height: 32

                                Rectangle {
                                    anchors.fill: parent
                                    radius: Theme.cornerRadiusS
                                    color: rowMouse.containsMouse ? Theme.withAlpha(Theme.secondary, 0.16) : "transparent"
                                }

                                Rectangle {
                                    visible: index > 0
                                    anchors.top: parent.top
                                    anchors.left: parent.left
                                    anchors.right: parent.right
                                    anchors.leftMargin: 8
                                    anchors.rightMargin: 8
                                    height: 1
                                    color: Theme.withAlpha(Theme.outline, 0.24)
                                }

                                Row {
                                    anchors.fill: parent
                                    anchors.leftMargin: 10
                                    anchors.rightMargin: 10
                                    spacing: 8

                                    DIcon {
                                        name: modelData.isRule ? (root.hasMatchingRule ? "edit" : "rule") : modelData.icon
                                        size: 15
                                        color: rowMouse.containsMouse ? Theme.secondary : Theme.surfaceVariantText
                                        anchors.verticalCenter: parent.verticalCenter
                                    }

                                    StyledText {
                                        width: parent.width - 23
                                        text: modelData.isRule ? (root.hasMatchingRule ? I18n.tr("Edit window rule") : I18n.tr("Add window rule")) : modelData.text
                                        font.pixelSize: Theme.fontSizeSmall
                                        color: Theme.surfaceText
                                        elide: Text.ElideRight
                                        anchors.verticalCenter: parent.verticalCenter
                                    }
                                }

                                MouseArea {
                                    id: rowMouse
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: modelData.run()
                                }
                            }
                        }
                    }
                }

                // Bottom action split: Close | Kill
                Row {
                    width: parent.width
                    spacing: 6

                    readonly property real btnW: (width - spacing) / 2

                    QuickChip {
                        width: parent.btnW
                        iconName: "close"
                        label: "Close"
                        enabled: !!root.hyprAddress || root.pid > 0
                        onClicked: root.closeWindow()
                    }

                    QuickChip {
                        width: parent.btnW
                        iconName: "dangerous"
                        label: "Kill PID"
                        danger: true
                        enabled: root.pid > 0
                        onClicked: root.killWindow()
                    }
                }
            }
        }
    }

    component MetaRow: Item {
        id: mRow
        property string label: ""
        property string value: ""
        property bool mono: false
        signal clicked()

        height: 28

        Rectangle {
            anchors.fill: parent
            radius: Theme.cornerRadiusS
            color: mMouse.containsMouse && mRow.enabled ? Theme.withAlpha(Theme.primary, 0.10) : "transparent"
        }

        Row {
            anchors.fill: parent
            anchors.leftMargin: 10
            anchors.rightMargin: 8
            spacing: 8

            StyledText {
                width: 34
                text: mRow.label
                font.pixelSize: 11
                color: Theme.surfaceVariantText
                anchors.verticalCenter: parent.verticalCenter
            }

            StyledText {
                width: parent.width - 34 - 16 - 16
                text: mRow.value
                font.family: mRow.mono ? SettingsData.monoFontFamily : SettingsData.fontFamily
                font.pixelSize: 11
                color: Theme.surfaceText
                elide: Text.ElideMiddle
                anchors.verticalCenter: parent.verticalCenter
            }

            DIcon {
                name: "content_copy"
                size: 13
                color: mMouse.containsMouse ? Theme.primary : Theme.surfaceVariantText
                opacity: mMouse.containsMouse && mRow.enabled ? 1 : 0.35
                anchors.verticalCenter: parent.verticalCenter
            }
        }

        MouseArea {
            id: mMouse
            anchors.fill: parent
            hoverEnabled: true
            enabled: mRow.enabled
            cursorShape: mRow.enabled ? Qt.PointingHandCursor : Qt.ArrowCursor
            onClicked: mRow.clicked()
        }
    }

    component QuickChip: Rectangle {
        id: chip
        property string iconName: ""
        property string label: ""
        property bool danger: false
        property bool enabled: true
        signal clicked()

        height: 30
        radius: Theme.cornerRadiusS
        opacity: enabled ? 1.0 : 0.45
        color: chipMouse.containsMouse && enabled ? (danger ? Theme.withAlpha(Theme.error, 0.22) : Theme.withAlpha(Theme.primary, 0.16)) : Theme.withAlpha(Theme.surfaceContainerLow, 0.9)
        border.width: 1
        border.color: chipMouse.containsMouse && enabled ? (danger ? Theme.error : Theme.primary) : (danger ? Theme.withAlpha(Theme.error, 0.35) : Theme.outlineMedium)

        Row {
            anchors.centerIn: parent
            spacing: 5

            DIcon {
                name: chip.iconName
                size: 14
                color: chip.danger ? Theme.error : (chipMouse.containsMouse && chip.enabled ? Theme.primary : Theme.surfaceVariantText)
                anchors.verticalCenter: parent.verticalCenter
            }

            StyledText {
                text: chip.label
                font.pixelSize: 11
                font.weight: Theme.fontWeightMedium
                color: chip.danger ? Theme.error : Theme.surfaceText
                anchors.verticalCenter: parent.verticalCenter
            }
        }

        MouseArea {
            id: chipMouse
            anchors.fill: parent
            hoverEnabled: true
            enabled: chip.enabled
            cursorShape: chip.enabled ? Qt.PointingHandCursor : Qt.ArrowCursor
            onClicked: chip.clicked()
        }
    }
}
''')

#@ launcher-size
# 7) AppDrawerPopout.qml: unify launcher width & height with Dash / Sysmon / Control Center (520x490 logical = 624x588px @ 1.2)
p_ad = root / "Modules/AppDrawer/AppDrawerPopout.qml"
t = p_ad.read_text()
old_ad = "    popupWidth: 560\n    popupHeight: 640"
new_ad = "    popupWidth: 528\n    popupHeight: 498"
assert old_ad in t, "AppDrawerPopout size target missing"
p_ad.write_text(t.replace(old_ad, new_ad, 1))

#@ dash-width
# 8) DashMetrics.qml: 4 columns = 520.0 logical (624px @ 1.2)
p_dm = root / "Modules/DDash/DashMetrics.qml"
t = p_dm.read_text()
old_dm = "    readonly property real preferredColumnWidth: 128"
new_dm = "    readonly property real preferredColumnWidth: 121.5"
assert old_dm in t, "DashMetrics preferredColumnWidth target missing"
p_dm.write_text(t.replace(old_dm, new_dm, 1))

#@ control-center-width
# 9) CcMetrics.qml: 8 columns = 520.0 logical (624px @ 1.2), wider tiles avoid truncating labels
p_cc = root / "Modules/ControlCenter/CcMetrics.qml"
t = p_cc.read_text()
old_cc = "    readonly property real columnWidth: tileHeight"
new_cc = "    readonly property real columnWidth: 57.75"
assert old_cc in t, "CcMetrics columnWidth target missing"
p_cc.write_text(t.replace(old_cc, new_cc, 1))

#@ sysmon-tabs
# 10) SysmonDeviceContent.qml: calm obsidian inactive tabs instead of muddy secondaryContainer slabs
p_sdc2 = root / "Modules/ProcessList/SysmonDeviceContent.qml"
t = p_sdc2.read_text()
old_tab = "                checked: entry.key === root.currentKey\n                focusPolicy: checked ? Qt.StrongFocus : Qt.ClickFocus"
new_tab = (
    "                checked: entry.key === root.currentKey\n"
    "                unselectedColor: Theme.chipSurface\n"
    "                unselectedContentColor: Theme.surfaceVariantText\n"
    "                focusPolicy: checked ? Qt.StrongFocus : Qt.ClickFocus"
)
assert old_tab in t, "SysmonDeviceContent tab target missing"
p_sdc2.write_text(t.replace(old_tab, new_tab, 1))

#@ clock-card-tone
# 11) DashRegistry.qml: Clock card neutral obsidian tone matching Weather & Calendar
p_dr = root / "Modules/DDash/DashRegistry.qml"
t = p_dr.read_text()
old_ct = 'choice("tone", I18n.tr("Tone"), "primary", toneChoices)]'
new_ct = 'choice("tone", I18n.tr("Tone"), "", toneChoices)]'
assert old_ct in t, "DashRegistry clock tone target missing"
p_dr.write_text(t.replace(old_ct, new_ct, 1))

#@ popout-insets
# Bar popouts sit right under the bar, edges level with the outer segments (10px).
# They cover the window border, so two green lines never run side by side.
p_ph = root / "Widgets/DPopoutHost.qml"
t = p_ph.read_text()
old_px = (
    "        const leftGap = clear.left;\n"
    "        const rightGap = clear.right;"
)
new_px = (
    "        const wiredNs = popoutHandle?.layerNamespace ?? \"\";\n"
    "        const wiredTopBarPopout = wiredNs.startsWith(\"dms:\") && !wiredNs.startsWith(\"dms:dock\") && triggerY <= 70;\n"
    "        const leftGap = wiredTopBarPopout ? Math.max(clear.left, 10) : clear.left;\n"
    "        const rightGap = wiredTopBarPopout ? Math.max(clear.right, 10) : clear.right;"
)
assert old_px in t, "DPopoutHost X gap target missing"
t = t.replace(old_px, new_px, 1)

old_py = (
    "        case SettingsData.Position.Top:\n"
    "            return Math.max(topGap + overTop, Math.min(screenHeight - height - overBottom - bottomGap, triggerY + overTop));"
)
new_py = (
    "        case SettingsData.Position.Top: {\n"
    "            const wiredNs = popoutHandle?.layerNamespace ?? \"\";\n"
    "            const wiredTopInset = (wiredNs.startsWith(\"dms:\") && !wiredNs.startsWith(\"dms:dock\") && triggerY <= 70) ? -3 - popupGap : 0;\n"
    "            return Math.max(topGap + overTop, Math.min(screenHeight - height - overBottom - bottomGap, triggerY + wiredTopInset + overTop));\n"
    "        }"
)
assert old_py in t, "DPopoutHost Y gap target missing"
t = t.replace(old_py, new_py, 1)
p_ph.write_text(t)

#@ overview-clarity
# Overview: the current workspace is outlined even when empty; monitor name only with several monitors
p_ow = root / "Modules/WorkspaceOverlays/OverviewWidget.qml"
t = p_ow.read_text()
old_active = 'property bool shouldShowActiveIndicator: isActive && isOnThisMonitor && hasWindows'
new_active = 'property bool shouldShowActiveIndicator: isActive && isOnThisMonitor'
old_label = 'visible: labelItem.workspaceExists && labelItem.workspaceMonitorName !== ""'
new_label = old_label + ' && (Hyprland.monitors?.values?.length ?? 1) > 1'
assert old_active in t and old_label in t, "OverviewWidget.qml target not found"
p_ow.write_text(t.replace(old_active, new_active, 1).replace(old_label, new_label, 1))

#@ tray-attention
# Tray: the first icons stay on the bar, the rest go under the arrow (trayMaxVisibleItems).
# An app that asks for attention comes out onto the bar.
p_tb = root / "Modules/DBar/Widgets/SystemTrayBar.qml"
t = p_tb.read_text()
old = 'readonly property var visibleSortedTrayItems: allSortedTrayItems.filter(item => !root.isTrayIdHidden(root.getTrayItemKey(item)))'
new = '''readonly property var visibleSortedTrayItems: {
        const shown = allSortedTrayItems.filter(item => !root.isTrayIdHidden(root.getTrayItemKey(item)));
        const urgent = shown.filter(item => item.status === Status.NeedsAttention);
        return urgent.concat(shown.filter(item => !urgent.includes(item)));
    }'''
assert old in t, "SystemTrayBar.qml target not found"
p_tb.write_text(t.replace(old, new, 1))

#@ popout-padding
# Same 12px inner padding in every popout.
p_pm = root / "Common/PopoutMetrics.qml"
t = p_pm.read_text()
old = "readonly property real contentPadding: Theme.spacingL + Theme.densityStepS"
assert old in t, "PopoutMetrics target not found"
p_pm.write_text(t.replace(old, "readonly property real contentPadding: Theme.spacingM", 1))

#@ dash-padding
p_dm2 = root / "Modules/DDash/DashMetrics.qml"
t = p_dm2.read_text()
old = "readonly property real contentPadding: Theme.spacingM + Theme.densityStepXS"
assert old in t, "DashMetrics padding target not found"
p_dm2.write_text(t.replace(old, "readonly property real contentPadding: Theme.spacingM", 1))

#@ cpu-switch-tone
# Overall / Per thread switch: only the selected one is bronze.
p_cp = root / "Modules/ProcessList/CpuPane.qml"
t = p_cp.read_text()
old = "        checkEnabled: false\n        model: [I18n.tr(\"Overall\""
assert old in t, "CpuPane switch target not found"
p_cp.write_text(t.replace(old, "        checkEnabled: false\n        selectedColor: Theme.secondaryContainer\n        selectedContentColor: Theme.onSecondaryContainer\n        unselectedColor: Theme.chipSurfaceNested\n        unselectedContentColor: Theme.surfaceVariantText\n        model: [I18n.tr(\"Overall\"", 1))

#@ sysmon-tab-selected
# Selected tab is bronze, as in the launcher; green is kept for "on".
p_sd3 = root / "Modules/ProcessList/SysmonDeviceContent.qml"
t = p_sd3.read_text()
old = "                unselectedColor: Theme.chipSurface\n"
assert old in t, "SysmonDeviceContent selected tab target not found"
p_sd3.write_text(t.replace(old, "                selectedColor: Theme.secondaryContainer\n                selectedContentColor: Theme.onSecondaryContainer\n" + old, 1))

#@ dock-reveal-zone
# The hidden dock appears when the cursor is within 8px of the edge instead of exactly 1px.
# Easier to hit, especially over remote desktop.
p_db2 = root / "Modules/Dock/DockBody.qml"
t = p_db2.read_text()
old = "dockGeometry.motionThickness, _dpr) : 1;"
assert old in t, "DockBody reveal zone target not found"
t = t.replace(old, "dockGeometry.motionThickness, _dpr) : 8;")
old_y = "Math.min(bodyY - innerReach, dock.height - 1) : dock.height - 1;"
old_h = "            if (!expanded)\n                return 1;\n            return atEndEdge ? dock.height - y"
assert old_y in t and old_h in t, "DockBody input mask target not found"
t = t.replace(old_y, "Math.min(bodyY - innerReach, dock.height - 1) : dock.height - 8;", 1)
t = t.replace(old_h, old_h.replace("return 1;", "return 8;"), 1)
p_db2.write_text(t)

#@ popout-close-tone
# Sliders no longer flash grey while a popout closes.
p_ph2 = root / "Widgets/DPopoutHost.qml"
t = p_ph2.read_text()
old = "                visible: root.attached && root._contentRenderActive\n                enabled: root.shouldBeVisible\n"
assert old in t, "DPopoutHost content enabled target not found"
p_ph2.write_text(t.replace(old, old.replace("enabled: root.shouldBeVisible", "enabled: root.shouldBeVisible || root.isClosing"), 1))

#@ surface-border
# 2px border on every floating surface, like windows, segments and the dock.
p_bs = root / "Services/BlurService.qml"
t = p_bs.read_text()
old = "readonly property int borderWidth: (SettingsData.blurBorderEnabled ?? false) ? 1 : 0"
assert old in t, "BlurService border target not found"
p_bs.write_text(t.replace(old, old.replace("? 1 : 0", "? 2 : 0"), 1))

#@ dock-hover
# Hovered dock icon lifts 4px instead of 8, so it does not touch the border.
p_hb = root / "Modules/Dock/DockHoverBounce.qml"
t = p_hb.read_text()
old = "to: root.direction * root.distance * 0.2"
assert old in t, "DockHoverBounce target not found"
p_hb.write_text(t.replace(old, "to: root.direction * root.distance * 0.1", 1))

#@ dock-menu-gap
# Dock menus and window previews keep a gap from the dock.
for name, old in (
    ("DockContextMenuBase.qml", "(surfaceContext?.thickness ?? dockVisibleHeight) / 2 + Theme.spacingS;"),
    ("DockWindowPreview.qml", "(magnificationScale - 1.0) + Theme.spacingS"),
):
    p_dg = root / "Modules/Dock" / name
    t = p_dg.read_text()
    assert old in t, name + " gap target not found"
    p_dg.write_text(t.replace(old, old.replace("Theme.spacingS", "Theme.spacingL"), 1))

#@ dock-menu-escape
# Escape closes the dock menu.
p_dc = root / "Modules/Dock/DockContextMenuBase.qml"
t = p_dc.read_text()
old = "    WlrLayershell.keyboardFocus: WlrKeyboardFocus.None\n"
assert old in t, "DockContextMenuBase keyboard target not found"
p_dc.write_text(t.replace(old, """    WlrLayershell.keyboardFocus: root.visible ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None

    Shortcut {
        sequence: "Escape"
        enabled: root.visible
        onActivated: root.close()
    }
""", 1))

#@ notification-grid
# Notifications line up with the popouts.
p_np = root / "Modules/Notifications/Popup/NotificationPopup.qml"
t = p_np.read_text()
old_top = "return barInfo.topBar > 0 ? barInfo.topBar : Theme.popupDistance;"
assert old_top in t, "NotificationPopup target not found"
p_np.write_text(t.replace(old_top, "return barInfo.topBar > 0 ? barInfo.topBar - 13 : Theme.popupDistance;", 1))

#@ solid-borders
# Opaque popout and dock borders: translucent ones changed brightness over light windows.
p_sb = root / "Services/BlurService.qml"
t = p_sb.read_text()
old = "return Theme.withAlpha(Theme.primary, opacity);"
assert old in t, "BlurService colour target not found"
p_sb.write_text(t.replace(old, "return Qt.tint(Theme.background, Theme.withAlpha(Theme.primary, opacity));", 1))
p_sd = root / "Modules/Dock/DockBody.qml"
t = p_sd.read_text()
assert t.count(old) == 1, "DockBody colour target not found"
p_sd.write_text(t.replace(old, "return Qt.tint(Theme.background, Theme.withAlpha(Theme.primary, opacity));", 1))

#@ dock-no-overshoot
# The dock slides in without overshoot, otherwise its border flickers.
p_no = root / "Modules/Dock/DockBody.qml"
t = p_no.read_text()
old = 'Theme.springPreset(dock.usesConnectedFrameChrome ? "defaultSpatial" : "fastSpatial")'
assert old in t, "DockBody spring target not found"
p_no.write_text(t.replace(old, 'Theme.springPreset(dock.usesConnectedFrameChrome ? "defaultSpatial" : "standardDefaultSpatial")', 1))

#@ settings-nav-icons
# Settings icons in theme colors, no pastel tiles.
p_sm = root / "Modules/Settings/Widgets/SettingsMetrics.qml"
t = p_sm.read_text()
old = "readonly property bool navIconBadges: !Theme.classicStyle"
assert old in t, "navIconBadges not found"
p_sm.write_text(t.replace(old, "readonly property bool navIconBadges: false", 1))

#@ settings-search-avatar
# Profile button fits inside the search field; the list keeps a margin from the window border.
p_ss = root / "Modals/Settings/SettingsSidebar.qml"
t = p_ss.read_text()
old_av = "            buttonSize: Theme.avatarSize\n"
old_fl = "        anchors.bottom: parent.bottom\n        anchors.topMargin: SettingsMetrics.searchBarGap\n"
assert t.count(old_av) == 1 and t.count(old_fl) == 1, "SettingsSidebar targets not found"
t = t.replace(old_av, "            buttonSize: 28\n", 1)
p_ss.write_text(t.replace(old_fl, old_fl + "        anchors.bottomMargin: SettingsMetrics.paneMargin\n", 1))

#@ settings-hero-size
# Wallpaper preview: centered, 520px at most.
p_wc = root / "Modules/Settings/WallpaperColorsTab.qml"
t = p_wc.read_text()
old = "body: SettingsWallpaperHero {\n                    width: parent.width\n"
assert old in t, "wallpaper hero not found"
p_wc.write_text(t.replace(old, "body: SettingsWallpaperHero {\n                    width: Math.min(520, parent.width)\n                    x: Math.round((parent.width - width) / 2)\n", 1))
