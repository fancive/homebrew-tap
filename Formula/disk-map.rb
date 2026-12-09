class DiskMap < Formula
  desc "Fast macOS full + FSEvents incremental disk space scanner CLI"
  homepage "https://github.com/fancive/disk-map"
  version "0.3.0"
  license "MIT"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/fancive/disk-map/releases/download/v0.3.0/disk-map-cli-v0.3.0-macos-arm64.tar.gz"
      sha256 "ff5797c31b46eedb4351a5b82abb752b79c5f2c8760a82eb95621fe505175ad9"
    else
      url "https://github.com/fancive/disk-map/releases/download/v0.3.0/disk-map-cli-v0.3.0-macos-x64.tar.gz"
      sha256 "9f1ab476b1bc8b6ac02fc6a55c740944a74af73381fffc714232ff3a61829eb9"
    end
  end

  def install
    bin.install "disk-map"
  end

  test do
    assert_match "disk-map 0.3.0", shell_output("#{bin}/disk-map --version")
  end
end
