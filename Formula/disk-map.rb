class DiskMap < Formula
  desc "Fast macOS full + FSEvents incremental disk space scanner CLI"
  homepage "https://github.com/fancive/disk-map"
  version "0.2.1"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/fancive/disk-map/releases/download/v0.2.1/disk-map-cli-v0.2.1-macos-arm64.tar.gz"
      sha256 "11e309faaceb44ecc5cdb2353a92665056f6539fc4f793bb0162b85e131972f8"
    end
  end

  def install
    bin.install "disk-map"
  end

  test do
    assert_match "disk-map", shell_output("#{bin}/disk-map --help")
  end
end
