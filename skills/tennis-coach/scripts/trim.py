"""Render indexed segments to clean H.264 files and optionally stitch via FFmpeg Skill."""
import argparse, json, subprocess as sp, sys, csv, hashlib, shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def duration(path):
    return float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)]))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('video',type=Path);p.add_argument('index',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--ids',help='comma-separated IDs in desired order')
    p.add_argument('--crop',help='width:height:x:y in pixels, before scaling')
    p.add_argument('--jobs',type=int,default=2);p.add_argument('--join',action='store_true')
    p.add_argument('--width',type=int,default=1280)
    a=p.parse_args()
    doc=json.loads(a.index.read_text()); cuts=doc['clips']
    if a.ids:
        lookup={str(c['id']):c for c in cuts}
        ids=[i.strip() for i in a.ids.split(',')]
        missing=[i for i in ids if i not in lookup]
        if missing:p.error('unknown clip IDs: '+', '.join(missing))
        cuts=[lookup[i] for i in ids]
    if not cuts or len({int(c['id']) for c in cuts})!=len(cuts):p.error('expected nonempty selection of unique numeric IDs')
    if doc['source']!=a.video.name or abs(duration(a.video)-doc['duration'])>.2:p.error('index source mismatch')
    if any(not 0<=c['start']<c['end']<=doc['duration']+.001 for c in cuts):p.error('clip out of bounds')
    if a.crop and (len(a.crop.split(':'))!=4 or not all(x.isdigit() for x in a.crop.split(':'))):p.error('crop must be four numbers')
    d=a.out/'clips';d.mkdir(exist_ok=True,parents=True)
    stamp=d/'recipe.txt'
    signature=hashlib.sha256(repr([a.video.stat().st_size,a.video.stat().st_mtime_ns,a.crop,a.width,cuts]).encode()).hexdigest()
    if stamp.exists():
        if stamp.read_text()!=signature:p.error('different cut recipe already present, use a new folder')
    elif any(d.iterdir()):p.error('use an empty clips folder')
    else:stamp.write_text(signature)
    def render(c):
        path=d/f"{int(c['id']):03}.mp4"
        c['file']='clips/'+path.name
        dt=round(c['end']-c['start'],4)
        vf=('crop='+a.crop+',' if a.crop else '')+f"fps=30,scale='min({a.width},iw)':-2:flags=bicubic,setsar=1"
        if not path.exists():
            temp=path.with_suffix('.part.mp4')
            if temp.is_symlink():raise ValueError(temp)
            sp.run(['ffmpeg','-nostdin','-loglevel','error','-y','-threads','3','-ss',str(c['start']),'-i',str(a.video),
                '-t',str(dt),'-map','0:v:0','-map','0:a:0?','-map_metadata','-1','-map_chapters','-1','-vf',vf,
                '-c:v','libx264','-threads','3','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-ar','48000',
                '-b:a','112k','-movflags','+faststart',str(temp)],check=True)
            if abs(duration(temp)-dt)>.13:raise ValueError(f'{temp}: length mismatch')
            temp.rename(path)
        c['length']=duration(path)
        if abs(c['length']-dt)>.13:raise ValueError(f'{path}: length mismatch')
        return path
    paths=[]
    with ThreadPoolExecutor(a.jobs) as pool:
        for i,path in enumerate(pool.map(render,cuts)):
            paths.append(path)
            if i%10==0:print(i+1,'/',len(cuts),flush=True)
    doc['clips']=cuts
    with (a.out/'index.json').open('w') as f:json.dump(doc,f,indent=1)
    with (a.out/'rallies.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['id','source_start_s','source_end_s','tracked_shots','focus_strokes','file'])
        for c in cuts:w.writerow([c['id'],c['start'],c['end'],len(c['shots']) or '',', '.join(s['kind'] for s in c['shots'] if s['focus']),c['file']])
    if a.join:
        out=a.out/'reel.mp4'
        if out.exists():p.error('reel already exists')
        if len(paths)==1:shutil.copyfile(paths[0],out)
        else:sp.run([sys.executable,str(ROOT/'lib/ffmpeg/join.py'),*[str(x.resolve()) for x in paths],'--preset','veryfast','-o',str(out.resolve()),'--json-brief'],check=True)
        if abs(duration(out)-sum(c['length'] for c in cuts))>.1+.04*len(cuts):raise ValueError('check reel length')
if __name__=='__main__': main()
