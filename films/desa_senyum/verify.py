"""Fails the build if the captured video is missing frames, blank or frozen."""
import sys, subprocess
import numpy as np
path = sys.argv[1]
raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', path, '-vf', 'scale=54:96', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'])
f = np.frombuffer(raw, np.uint8).reshape(-1, 96*54).astype(float)
lit = (f.std(1) > 4).mean()
moving = (np.abs(np.diff(f, axis=0)).mean(1) > .05).mean()
print('frames=%d lit=%.2f moving=%.2f' % (len(f), lit, moving))
if len(f) < 1195 or lit < .85 or moving < .7:
    sys.exit('ERROR: capture check failed for ' + path)
