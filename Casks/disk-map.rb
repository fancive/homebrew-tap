cask "disk-map" do
  arch arm: "arm64", intel: "x64"

  version "0.3.1"
  sha256 arm:   "f90c87b044e09cea1426f96b02ea6b828761a2c0432899b4894735083e2c531d",
         intel: "47ee8035254e77d6f3927a8d76bceb5a68f718cd86db5e973541f8457012e543"

  url "https://github.com/fancive/disk-map/releases/download/#{version}/Disk-Map-v#{version}-macos-#{arch}.app.zip"
  name "Disk Map"
  desc "Fast macOS disk space map with full and FSEvents incremental scanning"
  homepage "https://github.com/fancive/disk-map"

  depends_on macos: :monterey

  app "Disk Map.app"

  zap trash: [
    "~/Library/Caches/com.fancive.disk-map",
    "~/Library/Caches/disk-map",
    "~/Library/Preferences/com.fancive.disk-map.plist",
  ]
end
