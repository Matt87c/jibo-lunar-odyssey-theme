# Compatibility evidence

Target minimum: installed jibo-tbd 3.1.8. The latest stable BEam release checked on 2026-11-28 was v3.2.1. Both tags expose the same 22 icon filenames in the three main-menu view configs and all six selected animation textures. This does not establish runtime behavior, device performance, or a successful installation.

- [BEam v3.1.8 theme format](https://github.com/Jibo-Revival-Group/BEam/blob/v3.1.8/docs/themes.md)
- [BEam v3.2.1 theme format](https://github.com/Jibo-Revival-Group/BEam/blob/v3.2.1/docs/themes.md)
- [BEam v3.1.8 main menu](https://github.com/Jibo-Revival-Group/BEam/tree/v3.1.8/@be/be/skills/main-menu/resources/views)
- [BEam v3.2.1 main menu](https://github.com/Jibo-Revival-Group/BEam/tree/v3.2.1/@be/be/skills/main-menu/resources/views)
- [HAL theme prior implementation and limitations](https://github.com/Matt87c/jibo-hal-eye-theme)

The validated core icons are introduction, things-to-do, fun-stuff, clock, personal-report, radio, pizza, gallery, photobooth, exercise, tips, settings, circuit-saver, word-of-the-day, joke, dance, surprise, full-report, weather, calendar, commute, and news. The extra `bad-apple` and `back` icons only apply when matching names are requested. No broad `icon.png` override is included because that would override unrelated skills.

Animation overrides: `happy-glow-01.png`, `eye_shape_03.png`, `eye_shape_04.png`, `eye_shape_05.png`, `eye_shape_06.png`, `eye_shape_08.png`. Their existence was confirmed in both versions' animation texture directories. A theme can only override matching assets; other animations may remain stock. Preserve native timing, shape and gaze; no runtime patches.

Upstream parser CI pins the release commits `262a6d558faa2158ae68a7fb5db96c80ab5e1824` and `b78efadd3d51251b45a4b96e3386543bfcf45ae7`. The parser was inspected remotely during authoring; direct local download was blocked by the environment, so the upstream parser check must run in GitHub CI before stable publication. The local static validator runs independently.
