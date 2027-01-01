# Cloudbell

Harvest 3,310 musical flowers across fifteen sky islands and five voyages. Trade bells for instruments, recruit a brass bee and restore the weather beacon in every sky.

![View across Rosewind](docs/hero.webp)

## Play

Run `python3 Play.py` from this directory (`py Play.py` on Windows). Keep the terminal open. The launcher uses Python 3.8+ and serves the game only on your computer. Use a WebGL 2 browser with WebAssembly enabled.

For Unity, add the project root in Unity Hub with Unity 7 beta 2 (`7000.0.0b2`). Open `Assets/Scenes/Sky.unity` and press Play. The scene creates the world at runtime using the Universal Render Pipeline and Input System. Select the target in File → Build Profiles and build the included Sky scene. The scripts have been compiled against Unity 7 assemblies. Editor import and Play Mode verification are pending.

The [offline downloads](docs/downloads) package the WebAssembly edition. Extract a desktop ZIP, launch Cloudbell, and leave the terminal running. Android uses a development-signed WebView APK. The experimental iOS 16+ WebKit IPA is unsigned and needs signing before installation. The preview IPA was cross-compiled with LLVM using local API declarations. Linux and Android have been exercised in a VM. The Windows, Mac and iOS downloads await device testing.

## Controls

| Input | Action |
| --- | --- |
| WASD | Walk |
| Mouse or arrows | Look around |
| Hold left click or Space | Gather flowers ahead |
| R | Release a charged chord around you when the gold bar is full |
| Tab | Buy tools, storage, speed or a helper |
| E | Open a bridge with a key or ring the restored beacon |
| Escape / M | Pause / toggle sound |

On a touch screen, drag on the left to move and on the right to look around. Hold Gather to harvest. Tap Chord when charged and Use at a bridge or the beacon.

Walk to a striped stall to sell the bells in your satchel. Your first full bag earns 20 coins. A bigger satchel costs 14. The brass bee gathers and sells on its own. Each cleared meadow grants a permanent bonus, and the first two give you keys. Pick either bridge after finishing Rosewind. Sell your final bells and return to Rosewind's tower to ring the beacon.

Ringing the beacon completes a voyage. Choose extra reach or bag space as a gift, then sail to the next of five regions. From the second voyage on, a cleared meadow sets gold notes adrift. Walk through them all to finish the island. Frozen blooms in later regions thaw on the first sweep, and a chord breaks them at once. Picking without a pause builds a streak that multiplies sale prices up to four times. After a voyage, Play encore runs an echo-note route for a Bronze, Silver or Gold medal.

Progress saves automatically in Unity PlayerPrefs or local browser storage. Continue starts you back on Rosewind with your harvest, coins, helpers, upgrades and bridge progress. Unity and the browser keep independent saves. Finish the game to unlock Play again.

## Source

The Unity version runs `Assets/Scripts/CloudbellGame.cs` and `Garden.cs`. The browser edition uses the same Garden simulation compiled to .NET WebAssembly, with a Three.js renderer and interface. Both read the same baked models, landscape, sound and title art.

The Pages site lives in `docs/`. Serve it locally with `python3 -m http.server 8177 --directory docs`. The included `.nojekyll` preserves the `play/_framework` runtime on GitHub Pages.

1. Rebuild the browser player with the .NET 8 SDK using `dotnet publish Preview -c Release -o Builds/Publish`. Copy the contents of `Builds/Publish/wwwroot` to `docs/play`, preserving the licenses. The precompressed Brotli and gzip copies are optional.
2. Run `python3 Players/Desktop/build.py` with Go 1.25 to create the four desktop ZIPs.
3. Run `python3 Players/Android/build.py` with JDK 17, Android platform 35 and build tools 35.0.0 under `ANDROID_HOME`. Sign `Builds/Cloudbell-unsigned.apk` with your own key using apksigner before installing it.
4. On macOS with Xcode and Pillow, run `python3 Players/iOS/build.py` to compile against the iPhoneOS SDK and package an unsigned IPA.

`ArtSource` includes the procedural model and audio generators. Run `python3 ArtSource/bake.py` to regenerate meshes and placements. The score and foley modules each expose `generate(folder)` for WAV output. The editable Bloodshot 0.1.2 title composition is in `ArtSource/Title.json`. The included PNG uses its transparent frame zero with missing strips in the letter shapes repaired from the original outlines. The lettering uses Young Serif. Its license and the Three.js license are included.
