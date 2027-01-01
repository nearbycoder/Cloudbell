"""Build an offline, unsigned APK from the published WebAssembly player."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile


def run(*command):
    subprocess.run(command, check=True)


source = Path(__file__).resolve().parent
site = source.parents[1] / "docs"
sdk = Path(os.environ["ANDROID_HOME"])
tools = sdk / "build-tools/35.0.0"
platform = sdk / "platforms/android-35/android.jar"
output = site.parent / "Builds" / "Cloudbell-unsigned.apk"
output.parent.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as folder:
    work = Path(folder)
    icon = work / "res/drawable-nodpi/icon.png"
    icon.parent.mkdir(parents=True)
    shutil.copy(site / "icon.png", icon)
    run(tools / "aapt2", "compile", "--dir", work / "res", "-o", work / "res.zip")
    unsigned = work / "game.apk"
    run(tools / "aapt2", "link", "-I", platform, "--manifest", source / "AndroidManifest.xml",
        "-o", unsigned, work / "res.zip")
    run("javac", "--release", "8", "-classpath", platform, "-d", work, source / "GameActivity.java")
    run(tools / "d8", "--lib", platform, "--min-api", "26", "--output", work, *work.rglob("*.class"))
    with zipfile.ZipFile(unsigned, "a", zipfile.ZIP_DEFLATED) as apk:
        apk.write(work / "classes.dex", "classes.dex")
        for asset in (site / "play").rglob("*"):
            if asset.is_file():
                apk.write(asset, "assets/" + asset.relative_to(site).as_posix())
    run(tools / "zipalign", "-f", "4", unsigned, output)
