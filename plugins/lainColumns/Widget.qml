import QtQuick
import Quickshell
import Quickshell.Widgets
import qs.Common
import qs.Services
import qs.Modules.Plugins

PluginComponent {
    id: root

    readonly property var columns: {
        const output = root.parentScreen?.name ?? NiriService.currentOutput;
        const ws = NiriService.allWorkspaces.find(w => w.output === output && w.is_active);
        if (!ws)
            return [];
        const pos = w => w.layout?.pos_in_scrolling_layout ?? [999, 999];
        return NiriService.windows.filter(w => w.workspace_id === ws.id).sort((a, b) => pos(a)[0] - pos(b)[0] || pos(a)[1] - pos(b)[1]);
    }

    readonly property var focused: columns.find(w => w.is_focused) ?? null
    readonly property var entry: focused ? DesktopEntries.heuristicLookup(focused.app_id) : null

    visible: columns.length > 0

    horizontalBarPill: Component {
        Row {
            spacing: 0

            IconImage {
                visible: !!root.focused
                anchors.verticalCenter: parent.verticalCenter
                implicitSize: root.iconSize
                source: Quickshell.iconPath(root.entry?.icon ?? root.focused?.app_id ?? "", "application-x-executable")
            }

            Text {
                visible: !!root.focused
                anchors.verticalCenter: parent.verticalCenter
                leftPadding: 8
                rightPadding: 9
                width: Math.min(implicitWidth, 220)
                elide: Text.ElideRight
                text: root.entry?.name ?? root.focused?.app_id ?? ""
                color: Theme.surfaceText
                font.family: Theme.fontFamily
                font.pixelSize: Theme.barTextSize(root.barThickness, root.barConfig?.fontScale)
            }

            Repeater {
                model: root.columns

                Item {
                    required property var modelData

                    anchors.verticalCenter: parent.verticalCenter
                    width: dot.width + 6
                    height: 18

                    Rectangle {
                        id: dot

                        anchors.centerIn: parent
                        width: parent.modelData.is_focused ? 18 : 6
                        height: 6
                        radius: 3
                        color: parent.modelData.is_focused ? Theme.primary : Theme.surfaceText
                        opacity: parent.modelData.is_focused ? 1 : (area.containsMouse ? 0.8 : 0.35)

                        Behavior on width {
                            NumberAnimation {
                                duration: 180
                                easing.type: Easing.OutCubic
                            }
                        }
                    }

                    MouseArea {
                        id: area

                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: NiriService.focusWindow(parent.modelData.id)
                    }
                }
            }
        }
    }

    verticalBarPill: horizontalBarPill
}
