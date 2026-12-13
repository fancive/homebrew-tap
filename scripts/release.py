#!/usr/bin/env python3
"""Release a reviewed main checkout using only local Keychain credentials."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import subprocess
import tempfile
import time

TAP = Path(__file__).resolve().parents[1]


def check(ok, reason):
    if not ok:
        raise SystemExit(reason)


def run(*args, cwd=TAP, capture=False, **env):
    result = subprocess.run(list(map(str, args)), cwd=cwd, check=True, text=True,
                            stdout=subprocess.PIPE if capture else None,
                            env={**os.environ, **env})
    return result.stdout.strip() if capture else None


def output(*args, **kwargs):
    return run(*args, capture=True, **kwargs)


def api(path, *args):
    return json.loads(output("gh", "api", path, *args))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checkout(path, project):
    def git(*args):
        return output("git", *args, cwd=path)
    remote = git("remote", "get-url", "origin").lower().removesuffix(".git")
    check(remote in (f"https://github.com/fancive/{project}", f"git@github.com:fancive/{project}"),
          f"Unexpected remote for {path}")
    check(git("branch", "--show-current") == "main" and not git("status", "--porcelain"),
          f"Expected a clean main checkout in {path}")
    commit = git("rev-parse", "HEAD")
    check(git("ls-remote", "origin", "refs/heads/main").split()[0] == commit,
          f"Push or update {path} first")
    return commit


def identity():
    ids = re.findall(r'([0-9A-F]{40}) "Developer ID Application: .*?\(([A-Z0-9]{10})\)"',
                     output("security", "find-identity", "-v", "-p", "codesigning"))
    if os.getenv("SIGNING_IDENTITY"):
        ids = [pair for pair in ids if pair[0] == os.environ["SIGNING_IDENTITY"]]
    check(len(ids) == 1, "Set SIGNING_IDENTITY to one Developer ID Application SHA-1")
    return ids[0]


def disk_build(src, work, commit, run_id, sign, profile):
    base = "repos/fancive/disk-map/actions/workflows/"
    def runs(workflow, event):
        path = f"{base}{workflow}.yml/runs?branch=main&event={event}&head_sha={commit}"
        return api(path)["workflow_runs"]
    ci = runs("ci", "push")
    check(ci and ci[0]["conclusion"] == "success", "Wait for CI on this commit to pass")
    if not run_id:
        previous = {r["id"] for r in runs("release", "workflow_dispatch")}
        run("gh", "api", base+"release.yml/dispatches", "-f", "ref=main", "--silent")
        for _ in range(30):
            time.sleep(4)
            fresh = [r for r in runs("release", "workflow_dispatch") if r["id"] not in previous]
            if fresh:
                run_id = fresh[0]["id"]
                break
        check(run_id, "No matching new workflow run. Retry with --run-id")
    print("Disk Map build", run_id, flush=True)
    run("gh", "run", "watch", run_id, "--interval", "20", "--exit-status",
        "-R", "fancive/disk-map", cwd=src)
    check(any(r["id"] == run_id and r["head_sha"] == commit and r["conclusion"] == "success"
              and r["head_repository"]["full_name"].lower() == "fancive/disk-map"
              for r in runs("release", "workflow_dispatch")), "Wrong release build or commit")
    run("gh", "run", "download", run_id, "-p", "release-assets-*", "-D", work, "-R", "fancive/disk-map", cwd=src)
    run(src/"scripts/sign-macos.sh", work, cwd=src, SIGNING_IDENTITY=sign, NOTARY_PROFILE=profile)
    dirs = list(work.glob("sign.*/out"))
    check(len(dirs) == 1, "Expected exactly one signed build")
    return dirs[0]


def panelet_build(src, work, version, sign, profile):
    run("bash", "scripts/test.sh", cwd=src)
    run("bash", "scripts/build.sh", cwd=src, UNIVERSAL="1", CODE_SIGN_IDENTITY=sign)
    app = src/"dist/Panelet.app"
    def pack(dest):
        run("ditto", "-c", "-k", "--keepParent", "--norsrc", "--noextattr", app, dest)
    submission = work/"submission.zip"
    pack(submission)
    result = json.loads(output("xcrun", "notarytool", "submit", submission, "--wait",
                              "--keychain-profile", profile, "--output-format", "json"))
    print("Apple submission", result["id"], result["status"])
    check(result["status"] == "Accepted", "Apple did not accept the app")
    run("xcrun", "stapler", "staple", app)
    out = work/"out"
    out.mkdir()
    archive = out/f"Panelet-{version}-universal.zip"
    pack(archive)
    (out/"SHA256SUMS").write_text(f"{sha(archive)}  {archive.name}\n")
    return out


def assets(product, v):
    if product == "panelet":
        return {"app": f"Panelet-{v}-universal.zip"}
    return {kind+arch: template.format(v, arch) for arch in ("arm64", "x64")
            for kind, template in (("app", "Disk-Map-v{}-macos-{}.app.zip"),
                                   ("cli", "disk-map-cli-v{}-macos-{}.tar.gz"))}


def verify(out, product, version, team):
    names = assets(product, version)
    sums = "SHA256SUMS" if product == "panelet" else "SHA256SUMS.txt"
    check({p.name for p in out.iterdir()} == set(names.values()) | {sums}, "Unexpected release files")
    check(set((out/sums).read_text().splitlines()) ==
          {f"{sha(out/n)}  {n}" for n in names.values()}, "Checksum manifest mismatch")
    for kind, name in names.items():
        dst = Path(tempfile.mkdtemp(dir=out.parent))
        if kind.startswith("app"):
            run("ditto", "-x", "-k", out/name, dst)
            item = dst/("Panelet.app" if product == "panelet" else "Disk Map.app")
            info = plistlib.loads((item/"Contents/Info.plist").read_bytes())
            expected = "local.panelet.windowmanager" if product == "panelet" else "com.fancive.disk-map"
            check(info["CFBundleIdentifier"] == expected and info["CFBundleShortVersionString"] == version,
                  "Unexpected app identifier or version")
            run("xcrun", "stapler", "validate", item)
            run("spctl", "-a", "-t", "execute", "-vv", item)
            binary = item/"Contents/MacOS"/info["CFBundleExecutable"]
        else:
            run("tar", "-xzf", out/name, "-C", dst, "disk-map")
            binary = item = dst/"disk-map"
        arches = {"arm64", "x86_64"} if kind == "app" else {"arm64" if kind.endswith("arm64") else "x86_64"}
        check(set(output("lipo", "-archs", binary).split()) == arches, "Wrong architecture")
        run("codesign", "--verify", "--all-architectures", "--deep", "--strict",
            "-R", f'=anchor apple generic and certificate leaf[subject.OU] = "{team}"', item)
        if kind.startswith("cli") and os.uname().machine in arches:
            check(output(item, "--version") == "disk-map "+version, "Wrong CLI version")


def tap_changes(product, version, out):
    names = assets(product, version)
    changes = {}
    for folder, prefix in (("Casks", "app"), ("Formula", "cli")):
        keys = [k for k in names if k.startswith(prefix)]
        if not keys:
            continue
        path = TAP/folder/f"{product}.rb"
        text = path.read_text()
        old = re.search(r'^  version "(\d+\.\d+\.\d+)"$', text, re.M)[1]
        check(tuple(map(int, version.split("."))) > tuple(map(int, old.split("."))), "Version must increase")
        text = text.replace(old, version)
        digests = iter(sha(out/names[k]) for k in keys)
        text, count = re.subn(r'(?<=")[a-f0-9]{64}(?=")', lambda _: next(digests), text)
        check(count == len(keys), "Unexpected Homebrew checksums")
        for key in keys:
            arch = "arm64" if key.endswith("arm64") else "x64"
            tag = ("v" if product == "panelet" else "") + version
            url = f"https://github.com/fancive/{product}/releases/download/{tag}/{names[key]}"
            check(url in text.replace("#{version}", version).replace("#{arch}", arch), "Unexpected download URL")
        run("ruby", "-c", "-e", text)
        changes[path] = text
    return changes


def publish(repo, tag, commit, out, notes, changes):
    run("gh", "release", "create", tag, "--repo", repo, "--target", commit,
        "--draft", "--notes-file", notes, "--title", tag, *sorted(out.iterdir()))
    expected = {p.name: "sha256:"+sha(p) for p in out.iterdir()}
    for draft in (True, False):
        meta = json.loads(output("gh", "release", "view", tag, "-R", repo,
                                 "--json", "isDraft,targetCommitish,assets"))
        check(meta["isDraft"] == draft and meta["targetCommitish"] == commit and
              {a["name"]: a["digest"] for a in meta["assets"]} == expected,
              "GitHub release verification failed")
        if draft:
            run("gh", "release", "edit", tag, "-R", repo, "--draft=false", "--latest")
    check(api(f"repos/{repo}/git/ref/tags/{tag}")["object"]["sha"] == commit, "Unexpected tag target")
    checkout(TAP, "homebrew-tap")
    for path, text in changes.items():
        path.write_text(text)
    run("git", "diff", "--check", "--", *changes)
    run("git", "-c", "user.name=fancive", "-c", "user.email=10972140+fancive@users.noreply.github.com",
        "commit", "-m", f"Update {repo} to {tag}", "--", *changes)
    pushed = output("git", "rev-parse", "HEAD")
    run("git", "-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential", "push", "origin", f"{pushed}:refs/heads/main")
    check(checkout(TAP, "homebrew-tap") == pushed, "Tap push failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("product", choices=["disk-map", "panelet"])
    parser.add_argument("--run-id", type=int, help="Use this Disk Map workflow dispatch on the exact commit")
    parser.add_argument("--source", type=Path)
    parser.add_argument("--publish", type=Path, metavar="NOTES", help="Publish with this Markdown file")
    args = parser.parse_args()
    name = args.product
    src = (args.source or TAP.parent/("Panelet" if name == "panelet" else name)).resolve()
    commit = checkout(src, name)
    if name == "panelet":
        version = plistlib.loads((src/"Info.plist").read_bytes())["CFBundleShortVersionString"]
    else:
        version = json.loads((src/"src-tauri/tauri.conf.json").read_text())["version"]
    check(re.fullmatch(r"\d+\.\d+\.\d+", version), "Expected a numeric version")
    tag = ("v" if name == "panelet" else "") + version
    repo = "fancive/" + name
    if args.publish:
        args.publish = args.publish.resolve()
        check(args.publish.read_text().strip(), "Release notes are required")
        checkout(TAP, "homebrew-tap")
        check(not output("git", "ls-remote", "origin", f"refs/tags/{tag}", cwd=src),
              f"Tag {tag} exists. Never overwrite a release")
    sign, team = identity()
    profile = os.environ.get("NOTARY_PROFILE")
    check(profile, "Set NOTARY_PROFILE to the local Keychain profile")
    work = Path(tempfile.mkdtemp(prefix=f"{name}-{version}-", dir=Path.home()/"Library/Caches"))
    print(repo, commit, tag, work, flush=True)
    # Isolate builds from ignored files and keep the user's dist directory intact.
    clone = work/"src"
    run("git", "clone", "--quiet", "--no-local", src, clone)
    check(output("git", "rev-parse", "HEAD", cwd=clone) == commit, "Source changed")
    if name == "panelet":
        out = panelet_build(clone, work, version, sign, profile)
    else:
        out = disk_build(clone, work, commit, args.run_id, sign, profile)
    verify(out, name, version, team)
    print("Verified", out)
    if args.publish:
        check(checkout(src, name) == commit, "Source changed during build")
        changes = tap_changes(name, version, out)
        publish(repo, tag, commit, out, args.publish, changes)
        print(f"https://github.com/{repo}/releases/tag/{tag}")


if __name__ == "__main__":
    main()
