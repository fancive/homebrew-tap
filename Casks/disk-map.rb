cask "disk-map" do
  arch arm: "arm64", intel: "x64"

  version "0.3.0"
  sha256 arm:   "e25f277e5d3edfc3e563ba76293a1d20ce39a4ec22d7ed5ae2c9bec5bcdc443b",
         intel: "c9c3429520fecc21d5a88bd5c03ce242cf977e4c7275c4ecd6dade248a3e0755"

  url "https://github.com/fancive/disk-map/releases/download/v#{version}/Disk-Map-v#{version}-macos-#{arch}.app.zip"
  name "Disk Map"
  desc "Fast macOS disk space map with full and FSEvents incremental scanning"
  homepage "https://github.com/fancive/disk-map"

  depends_on macos: ">= :monterey"

  app "Disk Map.app"

  zap trash: [
    "~/Library/Caches/com.fancive.disk-map",
    "~/Library/Caches/disk-map",
    "~/Library/Preferences/com.fancive.disk-map.plist",
  ]

  caveats <<~EOS
    This build is currently unsigned. If macOS reports it cannot be opened, run:
      xattr -cr "/Applications/Disk Map.app"
  EOS
end
