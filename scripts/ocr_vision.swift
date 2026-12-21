import AppKit
import Foundation
import Vision

func usage() -> Never {
    fputs("usage: ocr_vision IMAGE [--rotate 90|180|270] [--vertical]\n", stderr)
    exit(2)
}

guard CommandLine.arguments.count >= 2 else { usage() }

let path = CommandLine.arguments[1]
var rotateDegrees = 0
var forceVertical = false
var i = 2
while i < CommandLine.arguments.count {
    let arg = CommandLine.arguments[i]
    if arg == "--rotate", i + 1 < CommandLine.arguments.count {
        rotateDegrees = Int(CommandLine.arguments[i + 1]) ?? 0
        i += 2
        continue
    }
    if arg == "--vertical" {
        forceVertical = true
        i += 1
        continue
    }
    usage()
}

let url = URL(fileURLWithPath: path)
guard let image = NSImage(contentsOf: url) else {
    fputs("could not read image: \(path)\n", stderr)
    exit(1)
}

func rotated(_ image: NSImage, degrees: Int) -> NSImage {
    let normalized = ((degrees % 360) + 360) % 360
    if normalized == 0 { return image }
    let srcSize = image.size
    let newSize: NSSize
    if normalized == 90 || normalized == 270 {
        newSize = NSSize(width: srcSize.height, height: srcSize.width)
    } else {
        newSize = srcSize
    }
    let out = NSImage(size: newSize)
    out.lockFocus()
    let transform = NSAffineTransform()
    transform.translateX(by: newSize.width / 2, yBy: newSize.height / 2)
    transform.rotate(byDegrees: CGFloat(normalized))
    transform.translateX(by: -srcSize.width / 2, yBy: -srcSize.height / 2)
    transform.concat()
    image.draw(at: .zero, from: NSRect(origin: .zero, size: srcSize), operation: .copy, fraction: 1)
    out.unlockFocus()
    return out
}

let work = rotated(image, degrees: rotateDegrees)
guard let tiff = work.tiffRepresentation,
      let bitmap = NSBitmapImageRep(data: tiff),
      let cgImage = bitmap.cgImage
else {
    fputs("could not rasterize image: \(path)\n", stderr)
    exit(1)
}

let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.usesLanguageCorrection = true
request.recognitionLanguages = ["zh-Hans", "zh-Hant", "ja-JP", "en-US"]

let handler = VNImageRequestHandler(cgImage: cgImage, options: [:])
do {
    try handler.perform([request])
} catch {
    fputs("ocr failed: \(error)\n", stderr)
    exit(1)
}

let observations = request.results ?? []
let vertical: Bool
if forceVertical {
    vertical = true
} else if rotateDegrees % 180 != 0 {
    vertical = false
} else {
    let tall = observations.filter { $0.boundingBox.height > $0.boundingBox.width * 1.4 }.count
    vertical = observations.count >= 4 && tall * 2 >= observations.count
}

let sorted = observations.sorted { a, b in
    if vertical {
        if abs(a.boundingBox.origin.x - b.boundingBox.origin.x) > 0.02 {
            return a.boundingBox.origin.x > b.boundingBox.origin.x
        }
        return a.boundingBox.origin.y > b.boundingBox.origin.y
    }
    if abs(a.boundingBox.origin.y - b.boundingBox.origin.y) > 0.015 {
        return a.boundingBox.origin.y > b.boundingBox.origin.y
    }
    return a.boundingBox.origin.x < b.boundingBox.origin.x
}

for observation in sorted {
    if let text = observation.topCandidates(1).first?.string {
        print(text)
    }
}
