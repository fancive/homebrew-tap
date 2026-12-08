cask "disk-map" do
  version "0.2.1"
  sha256 "6bd6d5714f1b98234b1adb072fe9ca85816b5ce2a051078669f612fad37a5d03"

  url "https://github.com/fancive/disk-map/releases/download/v#{version}/Disk-Map-v#{version}-macos-arm64.app.zip"
  name "Disk Map"
  desc "Fast macOS disk space map with full and FSEvents incremental scanning"
  homepage "https://github.com/fancive/disk-map"

  depends_on arch: :arm64
  depends_on macos: ">= :monterey"

  app "Disk Map.app"

  zap trash: [
    "~/Library/Caches/com.fancive.disk-map",
    "~/Library/Caches/disk-map",
    "~/Library/Preferences/com.fancive.disk-map.plist",
  ]

  caveats <<~EOS
    This release is currently unsigned. If macOS blocks opening it, run:
      xattr -cr "/Applications/Disk Map.app"
  EOS
end
