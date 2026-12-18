"""Render a synchronized review from two local recordings and reviewed edit decisions."""
from pathlib import Path
import subprocess as sp, argparse, json, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
from trim import duration,ROOT

def face(size,bold=True):
    for name in (('/System/Library/Fonts/Supplemental/Arial Bold.ttf','DejaVuSans-Bold.ttf') if bold else ('/System/Library/Fonts/Supplemental/Arial.ttf','DejaVuSans.ttf')):
        try:return ImageFont.truetype(name,size)
        except OSError:pass
    return ImageFont.load_default(size=size)

def label(item,config,path):
    im=Image.new('RGBA',(1920,960),(0,0,0,0));d=ImageDraw.Draw(im)
    dark='#062e30';lime='#def779';paper='#f4f7ef'
    d.rectangle((0,0,1919,95),fill=dark)
    d.rectangle((0,816,1919,959),fill=dark)
    d.rectangle((804,96,811,815),fill=dark)
    def draw(x,y,s,w,sz,color,bold=True):
        while sz>17 and d.textlength(s,font=face(sz,bold))>w:sz-=1
        if d.textlength(s,font=face(sz,bold))>w:raise ValueError('Shorten caption '+s)
        d.text((x,y),s,font=face(sz,bold),anchor='lm',fill=color)
    draw(36,49,item['title'],730,42,paper)
    draw(840,49,item['tag'],1030,29,lime)
    draw(36,855,config.get('left','SIDE VIEW'),730,23,lime)
    draw(840,855,config.get('right','FULL COURT'),1030,23,lime)
    draw(36,911,item['cue'],1840,36,paper,False)
    im.save(path)
def fit(crop,w):
    if crop and (len(crop.split(':'))!=4 or not all(x.isdigit() for x in crop.split(':'))):raise ValueError('Use numeric w:h:x:y')
    return (f'crop={crop},' if crop else '')+f'scale={w}:720:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={w}:720:(ow-iw)/2:(oh-ih)/2:color=0x062e30,setsar=1'
def make(a,b,doc,s,art,out):
    length=float(s['length']);speed=float(s.get('speed',1))
    if not .5<=speed<=2 or length<=0:raise ValueError(s)
    label(s,doc,art)
    cmd=['ffmpeg','-v','error','-nostdin','-n','-filter_complex_threads','2']
    for path,start in [(a,s['a']),(b,s['b'])]:
        if float(start)<0:raise ValueError(s)
        cmd+=['-threads','2','-ss',str(start),'-t',str(length),'-i',str(path)]
    cmd+=['-i',str(art)]
    filters=[]
    for i,key,w in [(0,'crop_a',804),(1,'crop_b',1108)]:
        filters.append(f'[{i}:v]setpts=(PTS-STARTPTS)/{speed},fps=30,'+fit(s.get(key,doc.get(key)),w)+f'[v{i}]')
    filters+=['[v0]pad=1920:960:0:96:color=0x062e30[l]','[l][v1]overlay=x=812:y=96:shortest=1[p]',
              '[p][2:v]overlay=repeatlast=1:format=auto,format=yuv420p[v]']
    if not doc.get('mute'):
        filters.append(f'[0:a:0]asetpts=PTS-STARTPTS,atempo={speed},apad[a]')
    cmd+=['-filter_complex',';'.join(filters),'-map','[v]']
    if not doc.get('mute'):cmd+=['-map','[a]','-c:a','aac','-ar','48000','-b:a','144k','-shortest']
    cmd+=['-t',str(length/speed),'-map_metadata','-1','-map_chapters','-1','-c:v','libx264','-threads','3',
         '-preset','veryfast','-crf','19','-movflags','+faststart',str(out)]
    sp.run(cmd,check=True)
    if abs(duration(out)-length/speed)>.16:raise ValueError(f'Check sync and duration of {out}')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('primary','secondary','plan','out'):p.add_argument(arg,type=Path)
    a=p.parse_args()
    if a.out.exists():p.error('output exists')
    doc=json.loads(a.plan.read_text(encoding="utf-8-sig"))
    a.out.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory() as d:
        files=[]
        for i,s in enumerate(doc['segments']):
            print(s['title'],flush=True)
            out=Path(d)/f'{i:03d}.mp4' if len(doc['segments'])>1 else a.out
            make(a.primary,a.secondary,doc,s,Path(d)/'caption.png',out)
            files.append(str(out))
        if len(files)>1:
            sp.run([sys.executable,str(ROOT/'lib/ffmpeg/join.py'),*files,'--preset','veryfast','-o',str(a.out.resolve()),'--json-brief'],check=True)
    want=sum(s['length']/s.get('speed',1) for s in doc['segments'])
    if abs(duration(a.out)-want)>.1+.05*len(files):raise ValueError('duration mismatch')
if __name__=='__main__':main()
