cask "panelet" do
  version "1.1.0"
  sha256 "6ae1074c4fe1114e9b2c448596749135d73a26ad7a90e01535455018324bcb72"

  url "https://github.com/fancive/panelet/releases/download/v#{version}/Panelet-#{version}-universal.zip"
  name "Panelet"
  desc "Menu bar window manager with keyboard snapping and custom layouts"
  homepage "https://github.com/fancive/panelet"

  depends_on macos: ">= :sequoia"

  app "Panelet.app"

  zap trash: "~/Library/Preferences/local.panelet.windowmanager.plist"

  caveats <<~EOS
    This build is ad hoc signed and has not been notarized by Apple.
    macOS may block the first launch. To build locally, see the project README.
    To let Panelet move and resize windows, allow it in System Settings
    under Privacy & Security > Accessibility.
  EOS
end
