// Cuts a short, silent clip from a video and re-encodes it at a set width and bitrate (the Home reel thumbnail
// on phones). swiftc -O trim-video.swift -o trim-video && ./trim-video <in> <out.mp4> <start-s> <length-s> <width> <bits-per-second>
import AVFoundation

func run(_ a: [String]) async throws {
  let asset = AVURLAsset(url: URL(fileURLWithPath: a[1]))
  let start: Double = Double(a[3])!
  let length: Double = Double(a[4])!
  let outW: Int = Int(a[5])!
  let bps: Int = Int(a[6])!
  let tracks: [AVAssetTrack] = try await asset.loadTracks(withMediaType: .video)
  let track: AVAssetTrack = tracks[0]
  let size: CGSize = try await track.load(.naturalSize)
  let ratio: Double = Double(size.height) / Double(size.width)
  let outH: Int = Int((Double(outW) * ratio / 2.0).rounded()) * 2
  let t0 = CMTime(seconds: start, preferredTimescale: 600)
  let dur = CMTime(seconds: length, preferredTimescale: 600)

  let reader = try AVAssetReader(asset: asset)
  reader.timeRange = CMTimeRange(start: t0, duration: dur)
  var readSettings: [String: Any] = [:]
  readSettings[kCVPixelBufferPixelFormatTypeKey as String] = kCVPixelFormatType_32BGRA
  readSettings[kCVPixelBufferWidthKey as String] = outW
  readSettings[kCVPixelBufferHeightKey as String] = outH
  let ro = AVAssetReaderTrackOutput(track: track, outputSettings: readSettings)
  reader.add(ro)

  let url = URL(fileURLWithPath: a[2])
  try? FileManager.default.removeItem(at: url)
  let writer = try AVAssetWriter(outputURL: url, fileType: .mp4)
  writer.shouldOptimizeForNetworkUse = true
  var comp: [String: Any] = [:]
  comp[AVVideoAverageBitRateKey] = bps
  comp[AVVideoProfileLevelKey] = AVVideoProfileLevelH264HighAutoLevel
  var ws: [String: Any] = [:]
  ws[AVVideoCodecKey] = AVVideoCodecType.h264
  ws[AVVideoWidthKey] = outW
  ws[AVVideoHeightKey] = outH
  ws[AVVideoCompressionPropertiesKey] = comp
  let input = AVAssetWriterInput(mediaType: .video, outputSettings: ws)
  input.expectsMediaDataInRealTime = false
  writer.add(input)
  reader.startReading()
  writer.startWriting()
  writer.startSession(atSourceTime: t0)
  var n = 0
  while let sb = ro.copyNextSampleBuffer() {
    while !input.isReadyForMoreMediaData { usleep(1000) }
    input.append(sb)
    n += 1
  }
  input.markAsFinished()
  await writer.finishWriting()
  print("wrote \(n) frames \(outW)x\(outH) -> \(a[2])")
}

let args = CommandLine.arguments
let sem = DispatchSemaphore(value: 0)
Task { try! await run(args); sem.signal() }
sem.wait()
