// face.swift FOLDER > face.json : per picture, the biggest face as fractions of the frame (origin top left):
// {"0001.jpg": {"eye": [x, y], "chin": y, "brow": y, "box": [x0, y0, x1, y1]}}      (Apple Vision, nothing to download)
import Foundation
import ImageIO
import Vision
guard CommandLine.arguments.count == 2 else { fatalError("usage: face FOLDER") }
let dir = URL(fileURLWithPath: CommandLine.arguments[1]); var out = [String: Any]()
for f in try FileManager.default.contentsOfDirectory(at: dir, includingPropertiesForKeys: nil) where ["jpg", "png"].contains(f.pathExtension.lowercased()) {
    try autoreleasepool {
        let o: [CFString: Any] = [kCGImageSourceCreateThumbnailFromImageAlways: true, kCGImageSourceCreateThumbnailWithTransform: true, kCGImageSourceThumbnailMaxPixelSize: 960]
        guard let s = CGImageSourceCreateWithURL(f as CFURL, nil), let im = CGImageSourceCreateThumbnailAtIndex(s, 0, o as CFDictionary) else { return }
        let q = VNDetectFaceLandmarksRequest(); try VNImageRequestHandler(cgImage: im).perform([q])
        guard let face = (q.results ?? []).max(by: { $0.boundingBox.width < $1.boundingBox.width }), let m = face.landmarks, let l = m.leftEye, let r = m.rightEye else { return }
        let b = face.boundingBox
        func pts(_ g: VNFaceLandmarkRegion2D) -> [(Double, Double)] { g.normalizedPoints.map { (Double(b.minX + b.width * $0.x), Double(1 - b.minY - b.height * $0.y)) } }
        func mid(_ p: [(Double, Double)]) -> (Double, Double) { (p.map(\.0).reduce(0, +) / Double(p.count), p.map(\.1).reduce(0, +) / Double(p.count)) }
        let a = mid(pts(l)), c = mid(pts(r)), jaw = m.faceContour.map { pts($0).map(\.1).max()! } ?? Double(1 - b.minY)
        out[f.lastPathComponent] = ["eye": [(a.0 + c.0) / 2, (a.1 + c.1) / 2], "chin": jaw, "dist": abs(a.0 - c.0), "box": [Double(b.minX), Double(1 - b.maxY), Double(b.maxX), Double(1 - b.minY)]]
    }
}
FileHandle.standardOutput.write(try JSONSerialization.data(withJSONObject: out, options: [.sortedKeys]))
