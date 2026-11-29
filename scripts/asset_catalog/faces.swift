// swiftc -O faces.swift -o faces ; ./faces file1 file2 ... > out.jsonl
// One JSON line per image: upright size, every face with eyes, pupils, pose,
// eye openness, capture quality, and whether a hand is close to that face.
import Foundation
import ImageIO
import Vision

func mean(_ pts: [CGPoint]) -> CGPoint {
    let n = CGFloat(max(pts.count, 1))
    return CGPoint(x: pts.map(\.x).reduce(0,+)/n, y: pts.map(\.y).reduce(0,+)/n)
}

let paths = Array(CommandLine.arguments.dropFirst())
for p in paths {
    autoreleasepool {
        let url = URL(fileURLWithPath: p)
        let options: [CFString: Any] = [kCGImageSourceCreateThumbnailFromImageAlways: true,
            kCGImageSourceCreateThumbnailWithTransform: true, kCGImageSourceThumbnailMaxPixelSize: 1280]
        guard let src = CGImageSourceCreateWithURL(url as CFURL, nil),
              let image = CGImageSourceCreateThumbnailAtIndex(src, 0, options as CFDictionary) else {
            print("{\"file\":\"\(p)\",\"error\":1}"); return
        }
        let W = Double(image.width), H = Double(image.height)
        let lm = VNDetectFaceLandmarksRequest()
        let q = VNDetectFaceCaptureQualityRequest()
        let hands = VNDetectHumanHandPoseRequest(); hands.maximumHandCount = 2
        let handler = VNImageRequestHandler(cgImage: image)
        let rect = VNDetectFaceRectanglesRequest()
        rect.revision = VNDetectFaceRectanglesRequestRevision3
        try? handler.perform([rect, hands])
        let rects = rect.results ?? []
        lm.inputFaceObservations = rects
        try? handler.perform([lm])
        let faces = lm.results ?? []
        func pose(_ f: VNFaceObservation) -> [Double] {
            // landmark results may drop pose: take it from the best-overlapping rectangle
            var best: VNFaceObservation? = nil; var bi = 0.0
            for r in rects { let i = r.boundingBox.intersection(f.boundingBox); let a = Double(i.width*i.height); if a > bi { bi = a; best = r } }
            let o = best ?? f
            return [o.roll?.doubleValue ?? 0, o.yaw?.doubleValue ?? 0, o.pitch?.doubleValue ?? 0]
        }
        q.inputFaceObservations = faces
        try? handler.perform([q])
        let quals = q.results ?? []
        // hand keypoints in top-left normalized coords
        var handPts: [CGPoint] = []
        for h in hands.results ?? [] {
            if let pts = try? h.recognizedPoints(.all) {
                for (_, v) in pts where v.confidence > 0.3 { handPts.append(CGPoint(x: v.location.x, y: 1 - v.location.y)) }
            }
        }
        var out: [[String: Any]] = []
        for (i, f) in faces.enumerated() {
            let b = f.boundingBox
            func img(_ r: VNFaceLandmarkRegion2D?) -> [CGPoint] {
                guard let r = r else { return [] }
                return r.normalizedPoints.map { CGPoint(x: b.minX + b.width * $0.x, y: 1 - (b.minY + b.height * $0.y)) }
            }
            let le = img(f.landmarks?.leftEye), re = img(f.landmarks?.rightEye)
            let lp = img(f.landmarks?.leftPupil), rp = img(f.landmarks?.rightPupil)
            guard !le.isEmpty, !re.isEmpty else { continue }
            let lc = mean(le), rc = mean(re)
            // openness: eye height / eye width in pixels
            func open(_ e: [CGPoint]) -> Double {
                let xs = e.map { Double($0.x) * W }, ys = e.map { Double($0.y) * H }
                let w = (xs.max()! - xs.min()!), h = (ys.max()! - ys.min()!)
                return w > 0 ? h / w : 0
            }
            // gaze proxy: pupil offset from eye centre, in eye widths (x) / heights (y)
            func gaze(_ e: [CGPoint], _ pu: [CGPoint]) -> [Double] {
                guard !pu.isEmpty else { return [0, 0] }
                let c = mean(e), pc = mean(pu)
                let xs = e.map { Double($0.x) * W }, ys = e.map { Double($0.y) * H }
                let w = max(xs.max()! - xs.min()!, 1), h = max(ys.max()! - ys.min()!, 1)
                return [(Double(pc.x - c.x) * W) / w, (Double(pc.y - c.y) * H) / h]
            }
            let fx0 = b.minX - b.width * 0.35, fx1 = b.maxX + b.width * 0.35
            let fy0 = 1 - b.maxY - b.height * 0.25, fy1 = 1 - b.minY + b.height * 0.45
            let near = handPts.filter { $0.x > fx0 && $0.x < fx1 && $0.y > fy0 && $0.y < fy1 }.count
            let ol = img(f.landmarks?.outerLips), il = img(f.landmarks?.innerLips)
            var mouth = 0.0
            if !il.isEmpty && !ol.isEmpty {
                let ih = (il.map { Double($0.y) }.max()! - il.map { Double($0.y) }.min()!) * H
                let ow = (ol.map { Double($0.x) }.max()! - ol.map { Double($0.x) }.min()!) * W
                mouth = ow > 0 ? ih / ow : 0
            }
            var rec: [String: Any] = [
                "box": [b.minX, 1 - b.maxY, b.width, b.height],
                "le": [lc.x, lc.y], "re": [rc.x, rc.y],
                "open": [open(le), open(re)],
                "gaze": [gaze(le, lp), gaze(re, rp)],
                "roll": pose(f)[0], "yaw": pose(f)[1], "pitch": pose(f)[2],
                "hand": near, "mouth": mouth,
            ]
            if i < quals.count, let qq = quals[i].faceCaptureQuality { rec["q"] = Double(qq) }
            out.append(rec)
        }
        let rec: [String: Any] = ["file": p, "w": W, "h": H, "faces": out, "hands": handPts.count]
        if let d = try? JSONSerialization.data(withJSONObject: rec), let s = String(data: d, encoding: .utf8) { print(s) }
        fflush(stdout)
    }
}
