// SPDX-License-Identifier: MIT
// 今日の判断（傘・服装・洗濯）
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.components as PC
import org.kde.kirigami as Kirigami

ColumnLayout {
    id: list
    required property var weather
    spacing: Kirigami.Units.smallSpacing
    Repeater {
        model: list.weather.adviceRows()
        RowLayout {
            required property var modelData
            Layout.fillWidth: true
            Layout.fillHeight: true
            PC.Label { text: modelData.name; opacity: 0.7; Layout.preferredWidth: 44 }
            PC.Label {
                text: modelData.text
                Layout.fillWidth: true; Layout.fillHeight: true
                font.weight: Font.DemiBold
                font.pixelSize: 24; minimumPixelSize: 12; fontSizeMode: Text.Fit
                verticalAlignment: Text.AlignVCenter
                elide: Text.ElideRight
            }
            PC.Label { text: modelData.note; opacity: 0.8 }
        }
    }
}
