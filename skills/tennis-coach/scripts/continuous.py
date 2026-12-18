"""Make a full session file with a chapter per clip produced by trim.py, without re-encoding the video."""
import argparse, json, subprocess as sp, tempfile
from pathlib import Path
from trim import duration
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('folder',type=Path)
    p.add_argument('--ids',type=Path,help='Optional JSON array from Export favorites')
    p.add_argument('--name',default='All clips.mp4')
    a=p.parse_args()
    if Path(a.name).name!=a.name or not a.name.endswith('.mp4'):p.error('specify an mp4 filename')
    folder=a.folder.resolve()
    doc=json.loads((folder/'index.json').read_text())
    items={int(c['id']):c for c in doc['clips']}
    ids=json.loads(a.ids.read_text()) if a.ids else list(items)
    if not ids or any(type(i)!=int or i not in items for i in ids):p.error('check the selected IDs against the clip index')
    out=folder/a.name
    if out.exists():p.error('choose an unused output name')
    total=0
    with tempfile.TemporaryDirectory(dir=folder) as work:
        paths=Path(work)/'in.ffconcat';meta=Path(work)/'titles.txt'
        with paths.open('w') as seq,meta.open('w') as f:
            print('ffconcat version 1.0',file=seq)
            print(';FFMETADATA1',file=f)
            for i in ids:
                c=items[i];src=folder/'clips'/f'{i:03}.mp4'
                if not src.is_file() or src.is_symlink():raise ValueError(src)
                dt=float(c['length']);s=int(c['start'])
                print(f"file '../clips/{i:03}.mp4'\nduration {dt:.6f}",file=seq)
                title=f"Clip {i}  |  {s//60:02}:{s%60:02}"
                if c['shots']:title+=f"  |  {len(c['shots'])} shots" if len(c['shots'])>1 else "  |  1 shot"
                print(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(total*1000)}\nEND={round((total+dt)*1000)}\ntitle={title}',file=f)
                total+=dt
        # Use the measured presentation timeline, including each clip's start offset.
        # Decode AAC once across all edits to remove encoder priming at joins.
        sp.run(['ffmpeg','-nostdin','-v','error','-n','-f','concat','-safe','0','-protocol_whitelist','file','-i',str(paths),
            '-f','ffmetadata','-i',str(meta),'-map','0:v:0','-map','0:a:0?','-map_metadata','1','-map_chapters','1',
            '-c:v','copy','-af','aresample=async=1:min_hard_comp=0.010:first_pts=0','-c:a','aac','-b:a','128k',
            '-movflags','+faststart',str(out)],check=True)
        check=json.loads(sp.check_output(['ffprobe','-v','error','-show_chapters','-show_streams','-of','json',str(out)]))
        if len(check['chapters'])!=len(ids) or any(not c.get('tags',{}).get('title') for c in check['chapters']) or abs(duration(out)-total)>.12:raise RuntimeError('timeline mismatch')
        for stream in check['streams']:
            if stream['codec_type'] in ('video','audio') and abs(float(stream['duration'])-total)>.15:raise RuntimeError('check sync')
        print(len(ids),'chapters,',round(total,2),'seconds')
if __name__=='__main__':main()
