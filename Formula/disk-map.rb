class DiskMap < Formula
  desc "Fast macOS full + FSEvents incremental disk space scanner CLI"
  homepage "https://github.com/fancive/disk-map"
  version "0.3.1"
  license "MIT"

  on_macos do
    if Hardware::CPU.arm?
      url "https://github.com/fancive/disk-map/releases/download/0.3.1/disk-map-cli-v0.3.1-macos-arm64.tar.gz"
      sha256 "467473c6c2be1acd81257afe8fd453c6d469aeed35635ab9472fc6d614954e67"
    else
      url "https://github.com/fancive/disk-map/releases/download/0.3.1/disk-map-cli-v0.3.1-macos-x64.tar.gz"
      sha256 "ebc3c5411d7a201f8051abdc16f1439830bd94966e6eacaa7a67c73b0f16d30b"
    end
  end

  def install
    bin.install "disk-map"
  end

  test do
    assert_match "disk-map 0.3.1", shell_output("#{bin}/disk-map --version")
  end
end
