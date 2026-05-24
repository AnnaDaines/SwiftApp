import SwiftUI

struct MetroMapCamera {
    var scale: Double = 0.52
    var lastScale: Double = 0.52

    var offset: CGSize = .zero
    var lastOffset: CGSize = .zero

    var fitted = false
    var viewport: CGSize = .zero

    mutating func fitIfNeeded(bounds: CGRect, viewport: CGSize) {
        guard !fitted else { return }
        guard viewport.width > 1, viewport.height > 1 else { return }

        self.viewport = viewport
        let fitScale = min(
            viewport.width / max(bounds.width, 1),
            viewport.height / max(bounds.height, 1)
        ) * 0.98

        let nextScale = clamp(fitScale * 1.36, min: 0.24, max: 2.2)

        scale = nextScale
        lastScale = nextScale

        offset = CGSize(
            width: (viewport.width - bounds.width * nextScale) / 2 - bounds.minX * nextScale,
            height: (viewport.height - bounds.height * nextScale) / 2 - bounds.minY * nextScale - viewport.height * 0.10
        )

        lastOffset = offset
        fitted = true
    }

    mutating func refitIfViewportChanged(bounds: CGRect, viewport: CGSize) {
        guard fitted else {
            fitIfNeeded(bounds: bounds, viewport: viewport)
            return
        }
        guard viewport.width > 1, viewport.height > 1 else { return }
        guard abs(self.viewport.width - viewport.width) > 0.5 ||
            abs(self.viewport.height - viewport.height) > 0.5
        else {
            return
        }

        fitted = false
        fitIfNeeded(bounds: bounds, viewport: viewport)
    }

    func screenPoint(from mapPoint: CGPoint) -> CGPoint {
        CGPoint(
            x: mapPoint.x * scale + offset.width,
            y: mapPoint.y * scale + offset.height
        )
    }

    func mapPoint(from screenPoint: CGPoint) -> CGPoint {
        CGPoint(
            x: (screenPoint.x - offset.width) / scale,
            y: (screenPoint.y - offset.height) / scale
        )
    }

    mutating func setScale(
        _ nextScale: Double,
        around anchor: CGPoint,
        bounds: CGRect,
        viewport: CGSize
    ) {
        let previousScale = max(scale, 0.001)
        let boundedScale = clamp(nextScale, min: 0.22, max: 6.2)

        let mapPoint = CGPoint(
            x: (anchor.x - offset.width) / previousScale,
            y: (anchor.y - offset.height) / previousScale
        )

        scale = boundedScale
        offset = CGSize(
            width: anchor.x - mapPoint.x * boundedScale,
            height: anchor.y - mapPoint.y * boundedScale
        )

        offset = clampedOffset(offset, bounds: bounds, viewport: viewport)
    }

    func clampedOffset(
        _ proposed: CGSize,
        bounds: CGRect,
        viewport: CGSize
    ) -> CGSize {
        let inset = 132.0

        let minX = viewport.width - bounds.maxX * scale - inset
        let maxX = inset - bounds.minX * scale
        let minY = viewport.height - bounds.maxY * scale - inset
        let maxY = inset - bounds.minY * scale

        return CGSize(
            width: clamp(proposed.width, min: min(minX, maxX), max: max(minX, maxX)),
            height: clamp(proposed.height, min: min(minY, maxY), max: max(minY, maxY))
        )
    }
}

private func clamp(_ value: Double, min lower: Double, max upper: Double) -> Double {
    Swift.min(Swift.max(value, lower), upper)
}
