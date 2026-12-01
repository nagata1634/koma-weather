// SPDX-License-Identifier: MIT
// 今日の流れ: 気温の線と、降水確率の棒。これから 24 時間
import QtQuick
import org.kde.plasma.components as PC
import org.kde.kirigami as Kirigami

Item {
    id: graph
    required property var weather
    property bool compact: false
    readonly property var all: weather.data_.hours
    readonly property int stepHours: all.length > 1 ? Math.max(1, Math.round((new Date(all[1].at) - new Date(all[0].at)) / 3600000)) : 1
    readonly property var hours: all.slice(0, Math.ceil(24 / stepHours) + 1).filter(h => h.temp !== null)
    readonly property real low: Math.min(...hours.map(h => h.temp))
    readonly property real high: Math.max(...hours.map(h => h.temp))
    readonly property real headRoom: compact ? 18 : 46
    readonly property real footRoom: 20
    readonly property real barMax: Math.max(10, (height - headRoom - footRoom) * 0.5)
    function xOf(i) { return hours.length < 2 ? width / 2 : 18 + (width - 36) * i / (hours.length - 1) }
    function yOf(t) { return headRoom + 14 + (height - headRoom - footRoom - 24) * (1 - (t - low) / Math.max(1, high - low)) }
    readonly property int every: Math.max(1, Math.ceil(hours.length * 46 / Math.max(1, width)))

    Repeater { // 降水確率
        model: graph.hours
        Rectangle {
            required property var modelData
            required property int index
            width: Math.max(4, graph.width / graph.hours.length * 0.5)
            height: graph.barMax * (modelData.pop ?? 0) / 100
            x: graph.xOf(index) - width / 2
            y: graph.height - graph.footRoom - height
            radius: 2
            color: Qt.alpha(Kirigami.Theme.highlightColor, 0.45)
        }
    }
    Canvas {
        id: line
        anchors.fill: parent
        property var source: graph.hours
        property color ink: Kirigami.Theme.textColor
        onSourceChanged: requestPaint()
        onInkChanged: requestPaint()
        onWidthChanged: requestPaint()
        onHeightChanged: requestPaint()
        onPaint: {
            const c = getContext("2d")
            c.reset()
            c.strokeStyle = ink
            c.lineWidth = 2
            c.lineJoin = "round"
            c.beginPath()
            graph.hours.forEach((h, i) => i ? c.lineTo(graph.xOf(i), graph.yOf(h.temp)) : c.moveTo(graph.xOf(i), graph.yOf(h.temp)))
            c.stroke()
        }
    }
    Repeater {
        model: graph.hours
        Item {
            required property var modelData
            required property int index
            visible: index % graph.every === 0
            x: graph.xOf(index)
            Kirigami.Icon { visible: !graph.compact; source: graph.weather.icon(modelData.kind, modelData.at); width: 26; height: 26; x: -13; y: 0 }
            PC.Label { text: modelData.temp + "°"; font: Kirigami.Theme.smallFont; x: -width / 2; y: graph.yOf(modelData.temp) - height - 1 }
            PC.Label { text: graph.weather.clock(modelData.at); font: Kirigami.Theme.smallFont; opacity: 0.7; x: -width / 2; y: graph.height - height }
        }
    }
}
