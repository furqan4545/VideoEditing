import Foundation
import Vision
import AppKit
let dir = CommandLine.arguments[1]
for f in try! FileManager.default.contentsOfDirectory(atPath: dir).filter({ $0.hasSuffix(".jpg") }).sorted() { autoreleasepool {
  guard let img = NSImage(contentsOfFile: dir + "/" + f), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { return }
  let W = CGFloat(cg.width), H = CGFloat(cg.height), r = VNDetectFaceLandmarksRequest(); try? VNImageRequestHandler(cgImage: cg, options: [:]).perform([r])
  if let o = r.results?.first, let l = o.landmarks?.leftEye, let e = o.landmarks?.rightEye {
    func c(_ x: VNFaceLandmarkRegion2D) -> (CGFloat, CGFloat) { let p = x.pointsInImage(imageSize: CGSize(width: W, height: H)); let n = CGFloat(p.count); return (p.map{$0.x}.reduce(0,+)/n, H - p.map{$0.y}.reduce(0,+)/n) }
    let a = c(l), b = c(e); print("[\(Int(a.0)),\(Int(a.1)),\(Int(b.0)),\(Int(b.1)),\(Int(H - o.boundingBox.maxY*H))]") } else { print("null") }
} }
