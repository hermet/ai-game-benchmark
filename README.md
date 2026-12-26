# AI Game Benchmark

An experiment in generating small, visually rich browser games entirely with AI coding.

## NEBULA — Direct WebGL 2.0

A 120-second 3D space survival shooter. Defeat incoming fleets, collect energy to upgrade weapons, dodge enemy fire, and fight the dreadnought.

**[Play the WebGL demo](https://hermet.github.io/ai-game-benchmark/webgl/)**

- Desktop: A/D or left/right to bank, W/S or up/down to climb/dive. Hold and drag the mouse to steer as an alternative.
- Mobile: hold and drag on the arena. Weapons fire automatically.
- P / Esc or the Pause button pauses the mission.
- The Performance panel displays live rendering statistics.

## Package size

Measured on the actual standalone `webgl/index.html` file (including JavaScript, CSS, HTML, shaders and all procedural assets):

| Encoding | Bytes | KiB |
| --- | ---: | ---: |
| Uncompressed | 59,847 | 58.44 |
| Gzip (level 9) | 22,483 | 21.96 |
| Brotli (quality 11) | 19,610 | 19.15 |

These are local compression measurements, not measured network transfer sizes. The optional root redirect is excluded. No external libraries, fonts, images, audio assets, WASM, packages or build step are needed.

## Implementation

- Native WebGL 2.0 with GLSL ES 3.00 shaders
- Low third-person chase camera, 3D steering and forward flight through an asteroid corridor, responsive field of view, acceleration-dependent streaks and peripheral radial blur
- Original procedural Vesper starfighter with separate beveled armor, titanium hull, amber canopy, radiator vents, rivets, twin recessed exhaust nozzles, and distance-based mesh LOD; analytic metal reflections, textured rocky asteroids, and shader-based nebula, gas giant and stars
- GPU instancing, dynamic local light from explosions and weapons, emissive particle sprites, turbulent procedural fire/gas plumes with sorted alpha blending, incandescent sparks, tumbling solid fragments, brief flash, fading local light and camera shake, plus two-pass half-resolution bloom with edge-aware post-process antialiasing
- Reflections are analytic approximations, not ray tracing or scene-reflection buffers; asteroid scenery is decorative; explosion plumes are procedural sprites, not volumetric fluid dynamics
- Variable-resolution rendering capped at 1.6× device pixel ratio and 1600 px on the longest edge
- Three escalating waves, auto-fire with limited aim assist, weapon progression, energy and healing pickups, final boss
- Game logic, collision detection and UI implemented in plain JavaScript and HTML/CSS

## Reproduce

Open `webgl/index.html` in a WebGL 2.0-capable browser, or serve the repository:

```sh
python3 -m http.server 8080
# Open http://localhost:8080/webgl/
node benchmark/size.mjs
node benchmark/smoke.cjs
```

The smoke test exercises the JavaScript simulation using mocked WebGL/DOM calls (including simultaneous lateral and vertical steering, speed response, boss arrival, mission completion, pause and restart); it does not verify shader compilation, real rendering or GPU performance. The game also exposes an opt-in browser test hook at `?test=1`.

### Optional native shader/render validation

On Linux with Mesa EGL/GLES 3 and Python Pillow installed:

```sh
node benchmark/native-capture.cjs webgl/index.html /tmp/nebula-gl-events.json 1280 720
python benchmark/native-render.py /tmp/nebula-gl-events.json /tmp/nebula-native
```

The capture script records WebGL calls from the original game scripts, including the mesh buffers, textures, shaders and draw calls. The native replay compiles/links GLSL ES shaders and renders menu, launch, gameplay, boss and explosion scenes into an EGL pbuffer. It is a rendering smoke test, not a browser compatibility or performance test. Both 1280×720 and 390×844 passed on Mesa llvmpipe OpenGL ES 3.2, with no GL errors. These optional scripts and their dependencies are not part of the standalone game. The cloud browser does not expose WebGL 2.0; real-device browser testing remains pending.

## Benchmark methodology

The in-game panel reports one-second mean frame rate, frame interval, CPU-side frame processing time, submitted draw calls, triangle and point counts, entity count, framebuffer resolution, optional Chromium JS heap estimate and time from JS initialization to the first submitted frame. CPU frame time excludes asynchronous GPU execution; JS heap is not total runtime or GPU memory. FPS depends on device, driver, resolution, browser and workload.

For fair comparisons, use the same hardware, browser, resolution, visual quality and gameplay scenario. Collect load time, package size, frame times, memory and visual captures. Real-device FPS and total memory are not yet measured.

| Implementation | Status |
| --- | --- |
| JavaScript + WebGL Direct | Initial demo |
| JavaScript + WebGPU Direct | Planned |
| JavaScript + Three.js | Planned |
| JavaScript + ThorVG | Planned; needs a comparable 2D/vector workload or explicit visual fidelity qualification |

The remaining implementations have not yet been built or benchmarked. This project does not yet establish a performance ranking.
