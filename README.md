# AI Game Benchmark

An experiment in generating small, visually rich browser games entirely with AI coding.

## NEBULA — Direct WebGL 2.0

A 120-second 3D space survival shooter. Defeat incoming fleets, collect energy to upgrade weapons, dodge enemy fire, and fight the dreadnought.

**[Play the WebGL demo](https://hermet.github.io/ai-game-benchmark/webgl/)**

- Desktop: WASD / arrow keys to steer. Hold and drag the mouse to steer as an alternative.
- Mobile: hold and drag on the arena. Weapons fire automatically.
- P / Esc or the Pause button pauses the mission.
- The Performance panel displays live rendering statistics.

## Package size

Measured on the actual standalone `webgl/index.html` file (including JavaScript, CSS, HTML, shaders and all procedural assets):

| Encoding | Bytes | KiB |
| --- | ---: | ---: |
| Uncompressed | 42,400 | 41.41 |
| Gzip (level 9) | 15,889 | 15.52 |
| Brotli (quality 11) | 13,987 | 13.66 |

These are local compression measurements, not measured network transfer sizes. The optional root redirect is excluded. No external libraries, fonts, images, audio assets, WASM, packages or build step are needed.

## Implementation

- Native WebGL 2.0 with GLSL ES 3.00 shaders
- Procedurally generated 3D meshes and shader-based nebula, gas giant and stars
- GPU instancing, flat-lit meshes, additive particle sprites and two-pass half-resolution bloom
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

The smoke test exercises the JavaScript simulation using mocked WebGL/DOM calls; it does not verify shader compilation, real rendering or GPU performance. The game also exposes an opt-in browser test hook at `?test=1`.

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
