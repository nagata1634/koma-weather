// SPDX-License-Identifier: MIT
// 一週間。入る日数だけ出す。気温の幅は一週間の中での位置で見せる
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.components as PC
import org.kde.kirigami as Kirigami

Item {
    id: list
    required property var weather
    readonly property var week: weather.data_.week.filter(d => d.min !== null && d.max !== null)
    readonly property int count: Math.max(1, Math.min(week.length, Math.floor(height / 26)))
    readonly property real low: Math.min(...week.map(d => d.min))
    readonly property real high: Math.max(...week.map(d => d.max))
    Column {
        anchors.fill: parent
        Repeater {
            model: list.week.slice(0, list.count)
            RowLayout {
                required property var modelData
                width: list.width
                height: Math.min(48, list.height / list.count)
                spacing: Kirigami.Units.smallSpacing
                PC.Label { text: list.weather.weekday(modelData.date); Layout.preferredWidth: 22 }
                Kirigami.Icon { source: list.weather.icon(modelData.kind); Layout.preferredWidth: 22; Layout.preferredHeight: 22 }
                PC.Label { text: modelData.pop === null ? "" : modelData.pop + "%"; Layout.preferredWidth: 34; opacity: 0.8; horizontalAlignment: Text.AlignRight }
                PC.Label { text: modelData.min + "°"; Layout.preferredWidth: 28; opacity: 0.7; horizontalAlignment: Text.AlignRight }
                Item {
                    Layout.fillWidth: true
                    Layout.minimumWidth: 16
                    implicitHeight: 6
                    Rectangle { anchors.fill: parent; radius: 3; color: Qt.alpha(Kirigami.Theme.textColor, 0.15) }
                    Rectangle {
                        readonly property real span: Math.max(1, list.high - list.low)
                        x: parent.width * (modelData.min - list.low) / span
                        width: Math.max(6, parent.width * (modelData.max - modelData.min) / span)
                        height: 6; radius: 3
                        color: Kirigami.Theme.highlightColor
                    }
                }
                PC.Label { text: modelData.max + "°"; Layout.preferredWidth: 28; horizontalAlignment: Text.AlignRight }
            }
        }
    }
}
