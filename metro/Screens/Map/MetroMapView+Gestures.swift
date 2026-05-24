import SwiftUI

extension MetroMapView {
    func dragGesture(in size: CGSize) -> some Gesture {
        DragGesture(minimumDistance: 6)
            .onChanged { value in
                let proposed = CGSize(
                    width: camera.lastOffset.width + value.translation.width,
                    height: camera.lastOffset.height + value.translation.height
                )

                camera.offset = camera.clampedOffset(
                    proposed,
                    bounds: renderModel.coreBounds,
                    viewport: size
                )
            }
            .onEnded { _ in
                camera.lastOffset = camera.offset
            }
    }

    func zoomGesture(in size: CGSize) -> some Gesture {
        MagnifyGesture()
            .onChanged { value in
                let anchor = CGPoint(
                    x: value.startAnchor.x * size.width,
                    y: value.startAnchor.y * size.height
                )

                camera.setScale(
                    camera.lastScale * value.magnification,
                    around: anchor,
                    bounds: renderModel.coreBounds,
                    viewport: size
                )
            }
            .onEnded { _ in
                camera.lastScale = camera.scale
                camera.lastOffset = camera.offset
            }
    }

    var tapGesture: some Gesture {
        SpatialTapGesture()
            .onEnded { value in
                handleTap(at: value.location)
            }
    }

    func handleTap(at location: CGPoint) {
        let mapPoint = camera.mapPoint(from: location)

        if let station = hitStation(at: mapPoint) {
            onStationTap(station)
        }
    }

    func hitStation(at point: CGPoint) -> MetroStation? {
        renderModel.stationMarkers
            .min {
                distance($0.point, point) < distance($1.point, point)
            }
            .flatMap { marker in
                let hitRadius = 34 / max(camera.scale, 0.25)
                return distance(marker.point, point) < hitRadius
                    ? marker.representative
                    : nil
            }
    }
}
