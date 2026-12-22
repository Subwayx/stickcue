# StickCue

Turn a few lines of text into a looping stick-figure GIF. Use it for a tutorial, a project update or a quick storyboard. Rendering runs locally with Python and Pillow. No API key or video encoder required.

![Stick figure waves, walks and jumps](demo.gif)

## Render your first animation

Use Python 3.10 or newer. Run these commands in the project folder on macOS or Linux.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python stickcue.py demo.txt hello.gif
```

Open `hello.gif` in a browser to see the loop. Choose a fresh filename for each export.

## Write a script

Each line starts with a duration in seconds, followed by an action and the caption to show. Blank lines and lines starting with # are ignored.

```text
1.5 wave Hello, world!
2 walk One step at a time.
1.5 jump Ship it!
```

Choose `idle`, `wave`, `walk` or `jump`. Walking switches sides of the stage. Other actions stay in place. Captions accept up to 36 ASCII characters. Each cue lasts at least 0.25 seconds and the whole script can run up to 30 seconds. Timing rounds to the nearest 80 ms per cue. Output is a silent 640 × 360 GIF.

## Contribute

Run `python -m unittest -v` to check the parser and GIF export. To add an action, extend ACTIONS and the pose logic in frame(), then include a short example script and a test. For a rendering bug, share a minimal script, Python version and Pillow version.

MIT licensed. See [LICENSE](LICENSE).
