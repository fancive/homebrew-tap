cask "panelet" do
  version "1.2.0"
  sha256 "9cf302a9d3a92c30ce26cbc3964482d9db806b7b35434cf6db1098be5f8f4f0e"

  url "https://github.com/fancive/panelet/releases/download/v#{version}/Panelet-#{version}-universal.zip"
  name "Panelet"
  desc "Menu bar window manager with keyboard snapping and custom layouts"
  homepage "https://github.com/fancive/panelet"

  depends_on macos: :sequoia

  app "Panelet.app"

  zap trash: "~/Library/Preferences/local.panelet.windowmanager.plist"

  caveats <<~EOS
    To let Panelet move and resize windows, allow it in System Settings
    under Privacy & Security > Accessibility.
  EOS
end
