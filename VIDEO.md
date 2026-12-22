# MP4 export

From the StickCue folder, install Pillow and the optional video dependency.

```sh
python -m pip install -r requirements.txt imageio-ffmpeg
python video.py demo.txt animation.mp4
python video.py demo.txt narrated.mp4 --audio voice.wav
```

The exporter renders one pass at 640 × 360 and encodes H.264 at 25 fps. The animation determines the duration. Short audio is padded with silence and long audio is trimmed. Use a new output filename for each export. No online service is needed.
