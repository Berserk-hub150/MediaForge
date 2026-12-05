# MediaForge

**Media toolkit · local processing**

Independent open-source desktop application. Not affiliated with the upstream projects.

## Run

Python 3.11+ with Tkinter. On Linux install python3-tk if necessary.

```bash
python app.py
python app.py --list
```

CLI: `python app.py --tool TOOL --options '{"field":"value"}'` (shell quoting varies).

## Dependencies

FFmpeg and ffprobe on PATH; optional yt-dlp for public metadata and openai-whisper for local transcription (model download required).

## Scope

8 operations. No protected-media download or access bypass. Transcription translation is into English only.

The application uses locally installed command-line programs rather than bundling them. Commands run without a shell. Review outputs before sharing; logs may contain private data. This is an early release, not full parity with upstream tools.

## Tests

`python -m pip install pytest` then `python -m pytest -q`.

MIT license.
