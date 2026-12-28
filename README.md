# Vijayanagara | The Empire That Shaped Southern India

[![Rise and Fall of Vijayanagara](outputs/Vijayanagara_Thumbnail.jpg)](outputs/Vijayanagara_Thumbnail.jpg)

The final vertical documentary runs 2 minutes 58.5 seconds at 1080 × 1920, 30 fps. Its 42 shots combine 20 illustrations with 22 map sequences. The English captions, original narration, music and effects are included in the finished movie.

[Shorts cover](outputs/Vijayanagara_Shorts_Cover.jpg) · [Landscape thumbnail](outputs/Vijayanagara_Thumbnail.jpg) · [Frame samples](docs/frames.jpg) · [Captions](Recut/subtitles/English.srt) · [Historical notes](research/HISTORICAL_DOSSIER.md)

## Watch the final cut

Download the entire repository or clone it. Open a terminal at its root and run this with Python 3.10 or newer. Restoring the movie uses only the Python standard library.

```sh
python restore.py --only movie
```

Open **outputs/Vijayanagara_Recut.mp4**. The 120,307,233-byte MP4 is stored as numbered binary parts in [media](media). The script joins them in order and checks the SHA-256 digest in [manifest.json](media/manifest.json). It keeps any existing modified file intact. Run `python restore.py` to restore the audio sources as well.

## Edit the documentary

- [Timeline](Recut/edit/timeline.json) lists shot boundaries in frames, with exclusive stops. Numeric keys reference [maps](Recut/edit/maps.json). Text keys reference [illustrations](Recut/events.json) and their [art](Recut/art). Each dissolve spans 16 frames centred on the boundary.
- Edit route times, camera positions, dates and control changes in the map records. All event times use seconds from the start of the narration. The [QGIS project](Recut/gis/Vijayanagara.qgz) uses the local geography files. Rendering reads GeoJSON and the relief directly.
- The dated maps use layers 00 through 18. [Full-control study](outputs/Vijayanagara_Full_Control.png) and layer 19 are alternate illustrations. The film uses hatching for coastal ties and tribute. See the historical notes for the limits of these reconstructions.
- [Narration](Recut/source/Vijayanagara_narration.txt), [audio timing](research/AUDIO_TIMING_REPORT.md) and [English subtitles](Recut/subtitles) share the same 5,355-frame timeline. The mix uses the source MP3 and two audio reels.
- To regenerate the supplied edit decisions from code, run `python Recut/design.py`. This resets the timeline, maps and illustration timings using the baseline files. Skip this step to retain manual edits.

## Render from source

The renderer uses Windows with Georgia and Segoe UI fonts. The production environment used Python 3.13, FFmpeg with libx264 and libass, and FFprobe. Put both executables on PATH. QGIS is optional for map editing.

```sh
python -m pip install -r requirements.txt
python build.py
```

The build restores the audio reels, creates narration, score, effects and the mix in `Recut/audio`, regenerates captions, renders the shots and exports the MP4. It then runs the picture and caption checks. **Back up any manual edits to the movie, audio and captions before rebuilding.**

Use `python build.py --audio-only` to make the stems and captions. After that, `python build.py --keep-audio` keeps edits to the mix and captions during a new picture render. The [verification report](Recut/edit/QA.json) records the original delivery checks. Encoder versions can change the bytes of a rerender. Use the restore command for the exact approved export.

