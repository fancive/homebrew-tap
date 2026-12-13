cask "panelet" do
  version "1.1.1"
  sha256 "d5c91da87174512233bdfd29bf437477cde5775eeff85187b7afcfd7879a4590"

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
