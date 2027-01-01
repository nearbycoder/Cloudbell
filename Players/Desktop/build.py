"""Cross-compile the bundled browser edition with Go and package each download."""
from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import zipfile


source = Path(__file__).resolve().parent
site = source.parents[1] / "docs"
out = site / "downloads"
out.mkdir(exist_ok=True)
goroot = Path(subprocess.check_output(["go", "env", "GOROOT"], text=True).strip())

with tempfile.TemporaryDirectory() as temp:
    work = Path(temp)
    shutil.copy(source / "main.go", work)
    shutil.copytree(site / "play", work / "play")
    for platform, target, arch in [
        ("Linux", "linux", "amd64"),
        ("Windows", "windows", "amd64"),
        ("Mac-Apple", "darwin", "arm64"),
        ("Mac-Intel", "darwin", "amd64"),
    ]:
        binary = work / ("Cloudbell.exe" if target == "windows" else "Cloudbell")
        subprocess.run(
            ["go", "build", "-trimpath", "-ldflags=-s -w", "-o", binary, "main.go"],
            env=dict(os.environ, GOOS=target, GOARCH=arch, CGO_ENABLED="0"),
            cwd=work, check=True,
        )
        with zipfile.ZipFile(out / f"Cloudbell-{platform}.zip", "w", zipfile.ZIP_DEFLATED) as bundle:
            bundle.write(binary, binary.name)
            bundle.write(goroot / "LICENSE", "Go-LICENSE.txt")
            bundle.writestr("Readme.txt", "Extract and run Cloudbell, then keep its terminal open while playing. "
                            "The game opens in your default browser and runs entirely offline. "
                            "Use a browser with WebGL 2 and WebAssembly enabled.\n")
