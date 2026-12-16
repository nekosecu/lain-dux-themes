import QtQuick
import Quickshell
import qs.Common
import qs.Services
import qs.Modules.Plugins

PluginComponent {
    id: root

    readonly property var spaces: {
        const output = root.parentScreen?.name ?? NiriService.currentOutput;
        return NiriService.allWorkspaces.filter(w => w.output === output).sort((a, b) => a.idx - b.idx);
    }

    // at most five lines, a window that follows the active workspace
    readonly property int first: Math.max(0, Math.min(spaces.findIndex(w => w.is_active) - 2, spaces.length - 5))
    readonly property var shown: spaces.slice(first, first + 5)

    horizontalBarPill: Component {
        Column {
            id: stack

            readonly property real step: Math.min(7, 24 / Math.max(1, root.shown.length))

            spacing: 0

            Repeater {
                model: root.shown

                Item {
                    required property var modelData
                    required property int index
                    // a short stub at an end means there is more in that direction
                    readonly property bool more: (index === 0 && root.first > 0) || (index === root.shown.length - 1 && root.first + 5 < root.spaces.length)

                    width: 20
                    height: stack.step

                    Rectangle {
                        anchors.centerIn: parent
                        width: parent.modelData.is_active ? 18 : (parent.more ? 4 : 10)
                        height: Math.max(2, parent.height - 3)
                        radius: height / 2
                        color: parent.modelData.is_active ? Theme.primary : Theme.surfaceText
                        opacity: parent.modelData.is_active ? 1 : 0.35

                        Behavior on width {
                            NumberAnimation {
                                duration: 180
                                easing.type: Easing.OutCubic
                            }
                        }
                    }

                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        onClicked: Quickshell.execDetached(["niri", "msg", "action", "focus-workspace", String(parent.modelData.idx)])
                        onWheel: wheel => Quickshell.execDetached(["niri", "msg", "action", wheel.angleDelta.y > 0 ? "focus-workspace-up" : "focus-workspace-down"])
                    }
                }
            }
        }
    }

    verticalBarPill: horizontalBarPill
}
