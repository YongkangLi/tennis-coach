"""Build a small offline picker from generated court diagrams and synthetic hits."""

import argparse
import json
from pathlib import Path
import subprocess as sp
import sys
import wave

import cv2
import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / "skills/tennis-coach/scripts/highlights.py"
FPS, RATE = 30, 48000


def render_demo(out):
    out.mkdir(parents=True, exist_ok=False)
    clips, sound = [], np.zeros(15 * RATE)
    angles = [("Crosscourt", "Baseline", [0, 1, 0]),
              ("Down the line", "Attack", [0, 0, 0]),
              ("Change of direction", "Movement", [1, 0, 0])]
    rng = np.random.default_rng(52)
    movie = out/"Practice.mp4"
    cmd = ["ffmpeg", "-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "bgr24",
           "-s", "960x540", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
           "-pix_fmt", "yuv420p", "-preset", "veryfast", str(out/"court.mp4")]
    with sp.Popen(cmd, stdin=sp.PIPE) as enc:
        for i, (name, category, sides) in enumerate(angles):
            a = i*5
            hits = [a+.75, a+4.25]
            clips.append(dict(number=i+1, title=name, category=category, start=a,
                              end=a+5, hits=hits, detail="Synthetic timing example"))
            for h in [*hits, a+2.5]:
                t = np.arange(4800)/RATE
                signal = (.25*rng.standard_normal(len(t)) + .55*np.sin(2*np.pi*320*t))
                start = round(RATE*h)
                sound[start:start+len(t)] = signal*np.exp(-65*t)
            pts = np.array([(218+262*j, 145+255*s) for j, s in zip([0,2,0],sides)])
            controls = np.vstack([pts[0]+[220,0],pts,pts[-1]+[220,0]])
            canvas = np.full((540,960,3), (49,55,12), np.uint8)
            white, lime = (230,244,235), (105,246,223)
            cv2.rectangle(canvas,(153,90),(807,450),(132,98,23),-1)
            for y in [90,126,414,450]:
                cv2.line(canvas,(153,y),(807,y),white,2,cv2.LINE_AA)
            for x in [153,807]:
                cv2.line(canvas,(x,90),(x,450),white,2)
            cv2.rectangle(canvas,(299,126),(661,414),white,2)
            cv2.line(canvas,(299,270),(661,270),white,2)
            cv2.line(canvas,(480,76),(480,464),(35,41,10),8)
            cv2.line(canvas,(480,76),(480,464),white,2)
            cv2.putText(canvas,name,(153,57),0,1.05,white,2,cv2.LINE_AA)
            cv2.putText(canvas,"TIMING DEMO    /    0"+str(i+1),(563,55),0,.56,lime,1,cv2.LINE_AA)
            cv2.putText(canvas,"YOUR END",(153,494),0,.5,lime,1,cv2.LINE_AA)
            cv2.putText(canvas,"OPPOSITE END",(683,494),0,.5,white,1,cv2.LINE_AA)
            for f in range(5*FPS):
                frame = canvas.copy()
                t = f/FPS
                k = int(np.searchsorted([.75,2.5,4.25], t))
                when = [0,.75,2.5,4.25,5]
                u = (t-when[k])/(when[k+1]-when[k])
                p = np.rint(controls[k]*(1-u)+controls[k+1]*u).astype(int)
                cv2.line(frame,tuple(controls[k]),tuple(p),(185,193,112),2,cv2.LINE_AA)
                for cue, anchor in zip(when[1:-1], pts):
                    if 0 <= t-cue <= .27:
                        cv2.circle(frame,tuple(anchor),int(14+110*(t-cue)),lime,2,cv2.LINE_AA)
                cv2.circle(frame,tuple(p+[4,6]),10,(91,66,8),-1,cv2.LINE_AA)
                cv2.circle(frame,tuple(p),10,lime,-1,cv2.LINE_AA)
                enc.stdin.write(frame.tobytes())
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("Could not generate demo footage")
    with wave.open(str(out/"hits.wav"),"wb") as audio:
        audio.setparams((1,2,RATE,0,"NONE",""))
        audio.writeframes((sound.clip(-1,1)*31000).astype("<i2").tobytes())
    sp.run(["ffmpeg","-v","error","-n","-i",str(out/"court.mp4"),"-i",str(out/"hits.wav"),
            "-c:v","copy","-c:a","aac",str(movie)],check=True)
    plan = out/"plan.json"
    plan.write_text(json.dumps(dict(title="Court demo",clips=clips),indent=2),encoding="utf-8")
    sp.run([sys.executable,SCRIPT,"build",movie,plan,out/"Picker","--target","13",
            "--music","auto"],check=True)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New folder for generated files")
    render_demo(parser.parse_args().output.resolve())
