// Cut the main object out of a photo with Apple's Vision framework (the same "lift subject" macOS uses; no model download).
//   swiftc -O subjectmask.swift -o subjectmask && ./subjectmask IN.jpg OUT_mask.png
// Writes a grey mask the size of the photo: white = the objects in front, black = the background.
import Foundation
import Vision
import CoreImage
import AppKit

let args = CommandLine.arguments
guard args.count >= 3, let img = NSImage(contentsOfFile: args[1]), let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print("usage: subjectmask IN OUT"); exit(1) }
let req = VNGenerateForegroundInstanceMaskRequest()
let handler = VNImageRequestHandler(cgImage: cg, options: [:])
do {
  try handler.perform([req])
  guard let obs = req.results?.first else { print("no subject found"); exit(2) }
  print("instances:", obs.allInstances.count)
  let buf = try obs.generateScaledMaskForImage(forInstances: obs.allInstances, from: handler)
  let ci = CIImage(cvPixelBuffer: buf)
  let ctx = CIContext()
  guard let out = ctx.createCGImage(ci, from: ci.extent) else { exit(3) }
  let rep = NSBitmapImageRep(cgImage: out)
  try rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: args[2]))
  print("wrote", args[2], out.width, "x", out.height)
} catch { print("error:", error); exit(4) }
