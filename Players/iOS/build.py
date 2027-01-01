"""Build with Xcode or package an existing arm64 iPhoneOS executable."""
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys
import tempfile
import zipfile

from PIL import Image


source = Path(__file__).resolve().parent
site = source.parents[1] / "docs"
downloads = site / "downloads"
downloads.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as folder:
    app = Path(folder) / "Payload/Cloudbell.app"
    app.mkdir(parents=True)
    if len(sys.argv) == 2:
        shutil.copy(sys.argv[1], app / "Cloudbell")
    else:
        subprocess.run([
            "xcrun", "--sdk", "iphoneos", "clang", "-arch", "arm64", "-miphoneos-version-min=16.0",
            "-fobjc-arc", "-O2", source / "Cloudbell.m", "-framework", "UIKit",
            "-framework", "Foundation", "-framework", "WebKit", "-o", app / "Cloudbell",
        ], check=True)
    shutil.copytree(site / "play", app / "play")
    icon = Image.open(site / "icon.png").convert("RGB")
    for size, scale in [(60, 2), (60, 3), (76, 2)]:
        icon.resize((size*scale, size*scale)).save(app / f"Icon{size}@{scale}x.png")
    info = dict(
        CFBundleDisplayName="Cloudbell", CFBundleName="Cloudbell", CFBundleExecutable="Cloudbell",
        CFBundleIdentifier="com.nearbycoder.cloudbell", CFBundleVersion="2",
        CFBundleShortVersionString="0.2.0", CFBundlePackageType="APPL",
        CFBundleSupportedPlatforms=["iPhoneOS"], MinimumOSVersion="16.0",
        LSRequiresIPhoneOS=True, UIDeviceFamily=[1, 2], UIRequiresFullScreen=True,
        CFBundleIconFiles=["Icon60", "Icon76"], UILaunchScreen={},
        UIStatusBarHidden=True, UIViewControllerBasedStatusBarAppearance=False,
        UISupportedInterfaceOrientations=["UIInterfaceOrientationLandscapeLeft",
                                          "UIInterfaceOrientationLandscapeRight"],
    )
    (app / "Info.plist").write_bytes(plistlib.dumps(info))
    with zipfile.ZipFile(downloads / "Cloudbell-iOS.ipa", "w", zipfile.ZIP_DEFLATED) as archive:
        for file in app.rglob("*"):
            if file.is_file():
                archive.write(file, file.relative_to(folder))
