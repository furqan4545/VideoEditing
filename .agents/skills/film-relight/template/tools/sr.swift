// Apple's own video super resolution (VideoToolbox), on this Mac, nothing uploaded.  sr IN_DIR N | raw rgb48le 2560x1440 on stdout
import Foundation
import VideoToolbox
import CoreImage
@main struct M { static func main() async throws {
  let a = CommandLine.arguments, dir = a[1], n = Int(a[2])!, W = 1280, H = 720
  func log(_ s: String) { FileHandle.standardError.write((s + "\n").data(using: .utf8)!) }
  let s = VTSuperResolutionScalerConfiguration.supportedScaleFactors.min()!
  let c = VTSuperResolutionScalerConfiguration(frameWidth: W, frameHeight: H, scaleFactor: s, inputType: .video, usePrecomputedFlow: false, qualityPrioritization: .normal, revision: VTSuperResolutionScalerConfiguration.defaultRevision)!
  if c.configurationModelStatus == .downloadRequired { log("downloading Apple's model"); try await c.downloadConfigurationModel() }
  let p = VTFrameProcessor(); try p.startSession(configuration: c)
  func pool(_ at: [String: Any]) -> CVPixelBufferPool { var q: CVPixelBufferPool?; CVPixelBufferPoolCreate(nil, nil, at as CFDictionary, &q); return q! }
  let sp = pool(c.sourcePixelBufferAttributes as [String: Any]), dp = pool(c.destinationPixelBufferAttributes as [String: Any])
  func buf(_ q: CVPixelBufferPool) -> CVPixelBuffer { var b: CVPixelBuffer?; CVPixelBufferPoolCreatePixelBuffer(nil, q, &b); return b! }
  let ci = CIContext(), cs = CGColorSpace(name: CGColorSpace.itur_709)!, w2 = W * 2, h2 = H * 2
  var ps: VTFrameProcessorFrame?, po: VTFrameProcessorFrame?
  for i in 0..<n {
    let t = CMTime(value: CMTimeValue(i), timescale: 30)
    let img = CIImage(contentsOf: URL(fileURLWithPath: String(format: "%@/%04d.png", dir, i)), options: [.colorSpace: cs])!
    let sb = buf(sp); ci.render(img, to: sb, bounds: img.extent, colorSpace: cs)
    let db = buf(dp), sf = VTFrameProcessorFrame(buffer: sb, presentationTimeStamp: t)!, df = VTFrameProcessorFrame(buffer: db, presentationTimeStamp: t)!
    let prm = VTSuperResolutionScalerParameters(sourceFrame: sf, previousFrame: ps, previousOutputFrame: po, opticalFlow: nil, submissionMode: .sequential, destinationFrame: df)!
    try await p.process(parameters: prm)
    CVPixelBufferLockBaseAddress(db, .readOnly)
    let src = CVPixelBufferGetBaseAddress(db)!, rb = CVPixelBufferGetBytesPerRow(db)
    var out = [UInt16](repeating: 0, count: w2 * h2 * 3)
    out.withUnsafeMutableBufferPointer { o in let op = UnsafeMutablePointer(o.baseAddress!)
      DispatchQueue.concurrentPerform(iterations: h2) { y in
        let r0 = (src + (2 * y) * rb).assumingMemoryBound(to: Float16.self), r1 = (src + (2 * y + 1) * rb).assumingMemoryBound(to: Float16.self)
        for x in 0..<w2 { for k in 0..<3 { let j = x * 8 + k
          let v = (Float(r0[j]) + Float(r0[j + 4]) + Float(r1[j]) + Float(r1[j + 4])) * 0.25
          op[(y * w2 + x) * 3 + k] = UInt16(max(0, min(1, v)) * 65535) } } } }
    CVPixelBufferUnlockBaseAddress(db, .readOnly)
    out.withUnsafeBytes { FileHandle.standardOutput.write(Data($0)) }
    ps = sf; po = df; if i % 60 == 0 { log("\(i)") }
  }
  p.endSession(); log("done")
}}
