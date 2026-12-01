// SPDX-FileCopyrightText: 2026 nagata1634
// SPDX-License-Identifier: MIT
// 現在地。システムの位置情報（GeoClue）に尋ね、許可もそちらに任せる。値は保存しない。QtPositioning が無い環境では読み込まれないだけ
import QtQuick
import QtPositioning

Item {
    id: here
    signal found(real lat, real lon)
    signal failed()
    PositionSource {
        id: source
        active: true
        updateInterval: 30 * 60 * 1000
        preferredPositioningMethods: PositionSource.AllPositioningMethods
        onPositionChanged: if (position.latitudeValid && position.longitudeValid) {
            here.found(Math.round(position.coordinate.latitude * 100) / 100, Math.round(position.coordinate.longitude * 100) / 100) // 約 1km に丸める
            wait.stop()
        }
        onSourceErrorChanged: if (sourceError !== PositionSource.NoError) here.failed()
    }
    Timer { id: wait; interval: 45000; running: true; onTriggered: here.failed() }
}
