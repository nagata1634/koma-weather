// SPDX-FileCopyrightText: 2026 nagata1634
// SPDX-License-Identifier: MIT
// いまの天気・気温・降水確率だけを大きく
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.components as PC
import org.kde.kirigami as Kirigami

RowLayout {
    id: now
    required property var weather
    readonly property var hour: weather.data_.hours[0]
    spacing: Kirigami.Units.largeSpacing
    Kirigami.Icon {
        source: now.weather.icon(now.hour.kind, now.hour.at)
        Layout.fillHeight: true
        Layout.preferredWidth: Math.min(now.height, now.width * 0.38)
    }
    ColumnLayout {
        spacing: 0
        Layout.fillWidth: true
        PC.Label {
            Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredHeight: 2
            text: now.hour.temp + "°"
            font.pixelSize: 64; minimumPixelSize: 20; fontSizeMode: Text.Fit
            verticalAlignment: Text.AlignBottom
        }
        PC.Label {
            Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredHeight: 1
            text: now.weather.word(now.hour.kind)
            font.pixelSize: 26; minimumPixelSize: 13; fontSizeMode: Text.Fit
            font.weight: Font.DemiBold
            verticalAlignment: Text.AlignVCenter
        }
        PC.Label {
            Layout.fillWidth: true; Layout.fillHeight: true; Layout.preferredHeight: 1
            visible: now.hour.pop !== null
            text: i18n("降水 %1%", now.hour.pop)
            font.pixelSize: 22; minimumPixelSize: 12; fontSizeMode: Text.Fit
            verticalAlignment: Text.AlignTop
        }
    }
}
