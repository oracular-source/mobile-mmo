# Godot 4.x best practices for a 2D top-down pixel-art tab-target MMO on phones

Target: Godot 4.8 standard (GDScript), Compatibility renderer, Web export (no threads, GitHub Pages), later Android.
Tags: **[doc]** = official docs or release notes; **[community]** = forum or third party; **[general]** = widely known practice I didn't re-check this session.

**Version note:** On 8 Dec 2026 Godot 4.8 was at RC 3, with stable called "imminent". Check that the editor and export templates are the same 4.8 build, because a mismatch breaks web exports.

---

## 1. Project structure

- **Autoloads: only for true globals, and keep few.** Good candidates: `Game` (state machine and tick clock), `Net` (transport and authority seam), `Save`, `Audio`, `Events` (signal bus). Rules, combat and UI should not live in autoloads; that turns them into a god object, much like a single-file `index.html`. [general]
- **Data goes in custom `Resource` classes.** Use `class_name ClassDef extends Resource` and the same for `AbilityDef`, `MonsterDef`, `ItemDef` and `LootTable`, with `@export` fields saved as `.tres` files. You get type checks, inspector editing and sharing by reference.
  - These Resources are read-only templates. Per-entity runtime state (current HP, cooldowns) lives in plain objects or nodes. Call `duplicate()` only when a copy really has to change.
  - For bulk balance tables a sim edits, JSON or CSV loaded at startup is fine too. The current Python and JS pipelines may already produce it. Pick one source of truth per table. [general]
- **Composition over inheritance.** Build an entity scene from child components: `Health`, `Stats`, `AbilityCaster`, `Threat`, `Targetable`, `AnimatedSprite2D`, `Hitbox`.
  - Keep inheritance shallow. 4.5 added `@abstract` classes and methods, useful for a base like `Ability` with abstract `cast()`. 4.5 also added variadic arguments. [doc 4.5]
- **Signals vs direct calls.** Call down (a parent calls methods on its children), signal up (children emit, parents and UI listen).
  - Keep a small `Events` autoload bus for cross-cutting things: `damage_dealt`, `loot_dropped`, `chat_line`.
  - Don't use signals for the hot combat loop. Direct typed calls are cheaper and easier to trace. [general]
- **Folder layout.** Organize by feature, not by file type: `res://actors/player/`, `res://actors/monsters/`, `res://data/abilities/*.tres`, `res://world/zone1/`, `res://ui/hud/`, `res://sim/` (pure logic), `res://net/`, `res://tests/`, `res://addons/`. Use snake_case file names and PascalCase `class_name`. [general]
- **Scene-unique nodes.** Mark a node `%Name` in its scene and reach it with `%HealthBar`, so moving it in the tree doesn't break paths. Use them inside a scene only, never across scenes. [general]
- **Typed GDScript.** Type everything (`var hp: int`, `func f(x: float) -> void`, `Array[Monster]`). Typed dictionaries arrived in 4.4 (`Dictionary[StringName, int]`). [doc 4.4]
  - Typed code compiles to optimized opcodes and runs noticeably faster in hot loops (exact gains vary).
  - Turn on the "untyped declaration" warning in Project Settings so every file stays typed. [general]

## 2. Keep simulation separate from presentation

- Run game logic on a fixed tick. Either use `_physics_process` (set `physics/common/physics_ticks_per_second`, e.g. 20–30 for an MMO-style sim) or keep your own accumulator in the `Game` autoload. Visuals interpolate in `_process`.
  - 2D physics interpolation exists since 4.3 [doc 4.4 notes]. Turn it on so a low tick rate still looks smooth on 120 Hz screens.
- Keep sim code free of nodes where you can. `RefCounted` classes such as `CombatSim`, `Entity`, `AbilityResolver` and `ThreatTable` take inputs (intents) and return events.
  - Nodes subscribe to those events to play animations and sounds.
  - The same code then runs in a balance bot, a test, the client and a future server.
- **Headless runs.** `godot --headless --path . --script res://sim/run_balance.gd` (the script extends `SceneTree`, runs `N` fights and prints CSV) needs no GPU or window. It can run in GitHub Actions and replaces the current Python and JS sim harness once the logic is ported. [general]
  - On a fresh CI clone, run `godot --headless --import` first so resources and `class_name`s are imported. [general]
- **Test frameworks**
  - **GUT:** `godot -s addons/gut/gut_cmdln.gd -d --path "$PWD" -gexit`. Exit code is 0 when all tests pass, 1 on any failure. `-gjunit_xml_file=` writes JUnit XML. Add `--headless` in CI. [doc GUT]
  - **gdUnit4:** has an official GitHub Action (`MikeSchulze/gdUnit4-action`) and a CLI, and writes JUnit XML reports. [doc gdUnit4]
  - Either works. GUT is simpler. gdUnit4 has richer asserts, scene runners and the CI action.
  - Keep tests light, in line with the owner's preference: a few sim smoke tests plus balance runs.

## 3. 2D performance on mobile and web

- **Batching.** Compatibility (OpenGL/WebGL2) batches 2D; since 4.4 all backends do [doc 4.4]. A batch holds while items share texture, material/shader and blend mode, and other state.
  - Changing texture or material, a light touching items, custom shaders, and clipping all split batches.
  - So put sprites in atlases (one sheet per family; TileSet atlases already do this) and avoid giving every sprite its own unique `ShaderMaterial`.
  - Pixel art: **turn VRAM compression off** (use Lossless). [doc GPU optimization]
- **Overdraw.** Mobile tile-based GPUs pay for every transparent pixel. Keep big translucent overlays (fog, darkness, UI panels) few and small. [doc]
- **Y-sort.** Turn on `y_sort_enabled` on the entity layer (and on TileMapLayer for tall tiles). Set each sprite's origin at its feet. Use `z_index` sparingly, because it splits sorting.
- **TileMapLayer vs pre-baked images.** TileMapLayer (the 4.3+ node; `TileMap` is deprecated) draws by quadrants and is cheap.
  - Since 4.5 it merges cell collision shapes into larger ones, so there are fewer bodies. [doc 4.5]
  - Big pre-baked PNGs are also fine for static ground and cut draw calls further. They cost memory and download size (watch 4096 px texture limits on low-end phones).
  - A common middle ground: TileMapLayer for ground and collision, separate y-sorted props.
- **Node count.** There's no hard CanvasItem limit. Cost scales with visible items and per-node scripts that run every frame.
  - Turn off `_process` on idle entities (`set_process(false)`).
  - Use `VisibleOnScreenEnabler2D` to pause off-screen monsters' visuals.
  - For crowds of identical things, draw them with one `_draw()` or a `MultiMeshInstance2D`. [general]
- **Lights.**
  - `PointLight2D` is costly per light. A forum benchmark (renderer not stated) measured −30 fps for the first light and about −10 fps for each of the next few. [community]
  - On Compatibility, each light can re-draw the items it touches. [general; unsure of exact 4.8 internals]
  - Cheaper options, in order:
    - `CanvasModulate` for global darkness.
    - Additive-blend glow sprites for torches and spells, the same trick as canvas.
    - One full-screen darkness shader that cuts holes from a small array of light positions.
    - Light baked into the tiles.
  - Keep real `PointLight2D` for a handful of hero moments, with no shadows.
- **Particles.**
  - On web Compatibility, each GPUParticles2D type hitches the first time it fires because its shader compiles then. Web has no shader cache.
  - Fix: during loading, emit each effect for one frame behind a cover. [community, maintainer-endorsed]
  - `CPUParticles2D` is the safer default for web and phones: it avoids that shader path for simulation and does fine with small counts. There's a one-click convert option. [general]
- **Pooling and allocations.**
  - Pool damage numbers, projectiles, hit sparks and loot sprites: hide them and reuse them instead of `queue_free` plus `instantiate`.
  - Avoid building new Arrays, Dictionaries or Strings every frame in hot paths. Use `StringName` (`&"fire"`) for keys.
  - 4.8 adds non-allocating 2D physics query classes. [doc 4.8 beta 1]
- **Profiling.**
  - The Debugger has a Profiler, Visual Profiler and Monitors (FPS, draw calls, objects, nodes, orphan nodes).
  - In code, `Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)` feeds a `?dev`-style overlay.
  - 4.6 added Tracy and Perfetto tracing support. [doc 4.6]
  - Profile on a real phone with remote debug or a web build, not only the desktop.
- **Pixel art settings.**
  - Default Texture Filter: **Nearest**.
  - Stretch Mode **viewport** with Scale Mode **integer**, a base size such as 640×360 (scales cleanly to 720p, 1080p, 1440p and 4K), and Aspect **expand** for phones (anchor the UI). [doc Multiple resolutions]
  - `rendering/2d/snap/snap_2d_transforms_to_pixel` stops sub-pixel shimmer. Pair it with camera smoothing carefully, since snapping can add camera jitter. [general]
  - `canvas_items` mode suits crisp hi-res UI over pixel art. A common approach is viewport mode for the world plus a separately scaled UI (SubViewport world, native-res UI). Decide this early. [general]

## 4. Web export specifics

- **Threads.** Single-threaded is the default and preferred choice since 4.3. It needs no COOP/COEP headers, which GitHub Pages can't set, and it runs better on iOS and macOS Safari. [doc]
- **Renderer and runtime limits.** WebGL2 means Compatibility only. Background tabs pause the game. Fullscreen and audio need a user gesture first. Networking is limited to HTTP, WebSocket and WebRTC (no raw UDP or ENet). [doc]
- **Size and load time.**
  - The `.wasm` gzips to about a quarter of its size, and GitHub Pages compresses on the fly. [doc]
  - The 4.5 2D navigation server means pure-2D games don't need 3D in templates. [doc 4.5]
  - For phones, consider a custom export template with 3D, unused modules and advanced text server features turned off. That's a big size win but needs SCons builds, so defer it. [doc, general]
  - 4.5 turned WASM SIMD on by default, a CPU speedup. [doc 4.5]
  - Show a loading screen. Expect a cold first load of several MB on mobile data.
- **Audio.**
  - Since 4.3, web uses Web Audio **"Sample" playback**: low latency without threads, but no AudioEffects (reverb and similar), no procedural audio, and positional audio may misbehave. "Stream" mode has full features but more latency. [doc]
  - Start audio only after the first tap (a "Tap to start" screen).
  - The current location ambience design should rely on volume and crossfades, not bus effects.
- **Saving.**
  - `user://` maps to **IndexedDB**. It's lost in private browsing, needs cookies allowed, and `OS.is_userfs_persistent()` can give false positives. [doc]
  - Save small and often, and keep a cloud or export fallback for anything precious.
- **GitHub Pages caching.**
  - Exports use fixed names (`index.wasm`, `index.pck`, `index.js`), and Pages serves with a short browser cache (about 10 min) [general]. A visitor can mix a new `.js` with an old `.pck` or `.wasm`, which shows as an engine version or pck mismatch error.
  - If the PWA option is on, its service worker can serve the old build until it's unregistered. [doc]
  - Mitigations:
    - Leave PWA off at first.
    - Export to a versioned folder (`/build-123/`) with a tiny root redirect, or add `?v=<commit>` to the asset URLs in the HTML shell.
    - Show a build ID on screen. [general]

## 5. Android export later

- **Setup.**
  - You need the Android export templates, OpenJDK 17, the Android SDK (with build-tools and platform-tools), and a **debug keystore** (auto-generated) for testing. A **release keystore** is needed for Play Store builds; keep it backed up, because losing it means you can't update the app.
  - 4.8 can download and manage the Android and Java SDKs automatically from the editor. [doc 4.8 beta 1]
  - Use the Gradle build for plugins and AAB. Play requires target-SDK updates yearly. [general]
- **Newer Android features.**
  - 4.5: 16 KB page-size support (now required by Play for new apps) and an edge-to-edge export option. [doc 4.5]
  - 4.6: Storage Access Framework, plus run-on-device via scrcpy. [doc 4.6]
  - 4.7: splash screen settings in the export options. [doc 4.7]
- **Touch.**
  - Use `InputEventScreenTouch` and `InputEventScreenDrag` (multi-touch via `index`).
  - Project Settings has "emulate mouse from touch" and "emulate touch from mouse" for desktop testing.
  - 4.7 added a built-in **VirtualJoystick** node. [doc 4.7]
  - 4.8 fixed duplicated button presses on touch. [doc 4.8]
- **Safe areas.** `DisplayServer.get_display_safe_area()` returns the safe rect. Convert it to viewport coordinates and pad HUD MarginContainers. This matters once edge-to-edge is on. [doc DisplayServer]
- **Battery, heat and 120 Hz.**
  - Cap frame rate (`Engine.max_fps = 60`, or offer 30, 60 and 120 options) and keep the physics tick low. 4.4 added automatic Swappy frame pacing on Android. [doc 4.4]
  - Use `OS.low_processor_usage_mode` for menus only.
  - Phones throttle after 10–15 minutes, so test long sessions, not 30-second runs. [general]
  - Renderer: Compatibility (GLES3) works on Android. 4.7 says the Mobile (Vulkan) renderer now matches or beats Compatibility in some benchmarks. Staying on Compatibility keeps web and Android the same. [doc 4.7]

## 6. Multiplayer later

- **High-level API.**
  - `MultiplayerAPI` plus a `MultiplayerPeer` (ENet, WebSocket or WebRTC; custom peers possible), with `@rpc` methods. Defaults are `"authority"`, `"call_remote"`, `"reliable"`, channel 0.
  - Each node has a multiplayer authority (the server, id 1, by default; change it with `set_multiplayer_authority`).
  - `multiplayer.get_remote_sender_id()` tells you who called. [doc]
- **MultiplayerSpawner and MultiplayerSynchronizer.**
  - The Spawner replicates instancing of listed scenes under a node.
  - The Synchronizer replicates chosen properties (with interval, visibility filters and on-change mode).
  - They're good for player and monster positions and HP. Use RPCs for discrete events (cast, hit, loot). [general/doc]
- **Browser peer-to-peer (today's model).**
  - `WebRTCMultiplayerPeer` works on web, and on native with the webrtc-native GDExtension.
  - It still needs a **signaling** channel (a WebSocket or the current signaling method) to exchange offers and ICE, plus STUN, and TURN for strict NATs.
  - One peer acts as id 1 "host" in a mesh or star layout. The current up-to-8 phone-to-phone design maps onto a star, with the host as authority. [doc WebRTC]
- **Dedicated server later.**
  - Swap the peer for `WebSocketMultiplayerPeer` (the browser can't use ENet) pointed at a headless Godot server.
  - Export with the **Dedicated Server** preset, which strips textures and audio, and run it with `--headless`. [doc]
- **The seam to build now.**
  - All game changes flow as **intents → authority → events**. Clients send "cast ability X on target Y"; the authority (host now, server later) validates against sim rules and broadcasts results.
  - Never let a client set HP or loot directly.
  - Put this behind the `Net` autoload: `is_authority()`, `submit_intent()`, signal `event_received`. Solo play routes through a local loopback.
  - The headless sim from section 2 then becomes the server core with no rewrite.
  - Use stable entity IDs (ints) instead of node paths.

## 7. UI

- **Layout.**
  - Build the HUD with Control nodes in a CanvasLayer. Use containers (`MarginContainer`, `HBox`/`VBox`, `GridContainer` for action bars) rather than absolute positions.
  - Set anchors with presets: top-left target frames, bottom-center 8-button bar, bottom-left joystick.
- **One Theme resource.** Put the Grave-iron greys, StyleBoxes, fonts and pixel font sizes in a single Theme and apply it at the root. Theme type variations cover button variants. Use a bitmap or pixel font with antialiasing off.
- **Newer UI features.**
  - 4.8: `auto_font_size` on Label and RichTextLabel; theme sounds for UI events.
  - 4.6: `pivot_offset_ratio`.
  - 4.5: FoldableContainer and experimental screen-reader support. [doc]
- **Phone vs PC.** Use the same scenes and swap layout at runtime: check `DisplayServer.is_touchscreen_available()` or the aspect ratio, then load a different HUD scene or toggle containers. Don't fork the logic. [general]
- **Touch joystick.**
  - Use 4.7's VirtualJoystick, or a custom Control that tracks the touch `index`.
  - Make it a floating joystick (it appears where the thumb lands in the left zone) with a dead zone. It should feed the **Input Map** actions (`move_*`) via `Input.action_press` / `parse_input_event`, so gameplay only reads actions. [doc 4.7, general]
- **Input Map.** Define actions such as `move_up`, `target_next`, `ability_1..8` and `interact`. Gameplay code reads actions only; keyboard, gamepad and touch all bind to them.

## 8. Asset pipeline

- **Importing sheets.**
  - Import PNG sheets as Lossless with Nearest filter and mipmaps off.
  - Build `SpriteFrames` with animations named `walk_n`, `walk_ne` … `idle_sw` (8 directions × states) for `AnimatedSprite2D`.
  - Pick the animation from the facing angle snapped to 45°. Mirroring W/E halves the art if the design allows; the owner's measured model sheets may forbid that, so check first.
- **Generate, don't hand-click.**
  - Making 8 directions × N states × M monsters in the editor UI is slow and error-prone.
  - Option A: keep the Python exporters as the source of truth and have them write a JSON manifest (frame rects, fps, loop). A small `@tool` EditorScript or an **EditorImportPlugin** turns sheet plus JSON into `.tres` SpriteFrames on import.
  - Option B: a post-import script (`EditorScenePostImport` is for scenes; for textures, use an import plugin or an EditorScript batch).
  - Option A keeps the current art workflow and lets the headless check scripts keep working. [general]
- **Atlases.** Keep one atlas per character family so batching holds. `AtlasTexture` regions are fine.
- **Audio.** Import as OGG for music and ambience (loop flag on), WAV for short SFX (lower latency on web Sample mode).

## 9. Pitfalls porting from JS/canvas, and version notes

- **Pitfalls.**
  - Don't port the single-file architecture. Split it into sim, presentation and net first, then port feature by feature against the sim tests.
  - The coordinate origin is a sprite's center unless you set offset or centered. Set feet origins for Y-sort.
  - Canvas `ctx.globalAlpha` / `filter` tricks become `modulate` and shaders. Per-sprite shaders break batching.
  - JS integer and float looseness becomes typed `int` vs `float`. Integer division truncates: `5/2 == 2`.
  - `setTimeout` loops become `Timer` nodes, `await get_tree().create_timer()`, or the tick.
  - The browser keeps running JS in hidden tabs while Godot pauses, which matters for host-authority P2P. Handle host-tab-hidden explicitly, e.g. host migration or a warning.
  - Expect a larger initial download than the JS game.
  - Floating-point determinism across peers isn't guaranteed. Authority broadcasts results; peers don't each simulate. [general]
- **Version notes.**
  - 4.3: TileMapLayer replaces TileMap; single-threaded web default; Web Audio sample playback; 2D physics interpolation. [doc]
  - 4.4: typed dictionaries; 2D batching on all backends; embedded game window in editor (Linux, Windows, Android); Android Swappy pacing; auto fallback to Compatibility. [doc]
  - 4.5: `@abstract` and variadic args; TileMapLayer merged collision; 2D-only navigation server (smaller exports); WASM SIMD by default; Android 16 KB pages and edge-to-edge; FoldableContainer; AccessKit screen reader. [doc]
  - 4.6: rotatable scene tiles in tile maps; Tracy and Perfetto profilers; Android scrcpy run and SAF; new editor theme. [doc]
  - 4.7: built-in VirtualJoystick; one-way collision in any direction; `Tween.tween_await()`; HDR output; Android splash options. [doc]
  - 4.8 (RC as of 8 Dec 2026): auto-sized Label fonts; Android SDK auto-download; non-allocating 2D physics queries; touch fixes; decals in Compatibility; scripts can no longer inherit their own inner classes; joypads ignored when the window is unfocused (new projects). [doc]
  - Unsure: whether 4.8 stable shipped after RC 3; the exact per-light cost model in 4.8 Compatibility; WebRTC GDExtension status for Android in 4.8. Verify these at port time.

---

## Sources
- https://godotengine.org/releases/4.4
- https://godotengine.org/releases/4.5/
- https://godotengine.org/releases/4.6/
- https://godotengine.org/releases/4.7/
- https://godotengine.org/article/dev-snapshot-godot-4-8-beta-1/
- https://godotengine.org/article/release-candidate-godot-4-8-rc-3
- https://godotengine.org/releases/4.3/
- https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html
- https://docs.godotengine.org/en/stable/tutorials/rendering/multiple_resolutions.html
- https://docs.godotengine.org/de/4.3/_sources/tutorials/performance/gpu_optimization.rst.txt
- https://docs.godotengine.org/en/4.8/tutorials/networking/high_level_multiplayer.html
- https://docs.godotengine.org/de/stable/tutorials/networking/webrtc.html
- https://docs.godotengine.org/en/stable/classes/class_displayserver.html
- https://docs.godotengine.org/en/4.8/tutorials/2d/particle_systems_2d.html
- https://gut.readthedocs.io/en/latest/Command-Line.html
- https://mikeschulze.github.io/gdUnit4/faq/ci
- https://github.com/MikeSchulze/gdUnit4-action
- https://forum.godotengine.org/t/handling-particle-shader-compilation-lag-in-godot-4-web-compatibility-renderer/36170
- https://forum.godotengine.org/t/pointlight2d-performance-and-optimization/137342
