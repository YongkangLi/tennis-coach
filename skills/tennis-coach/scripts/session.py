"""Build a compact, source-relative rally index. Times are seconds, never frame/FPS guesses."""
import argparse, json, sys, subprocess as sp
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import numpy as np
import cv2
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'lib/rallies'))
import split_rallies as tv

def signals(path):
    data=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-vn','-ac','1','-ar','8000','-f','s16le','-'])
    a=np.frombuffer(data,np.int16)
    a=a[:len(a)//40*40].reshape(-1,40)
    return np.std(a,axis=1,dtype=np.float32)

def fit(times,audio,radius):
    k=np.arange(-int(radius*200),int(radius*200)+1)
    anchors=[]
    times=np.asarray(times)
    for lo in np.arange(0,len(audio)/200,660):
        t=times[(times>max(lo,radius))&(times<min(lo+660,len(audio)/200-radius))]
        if len(t)<12: continue
        table=audio[np.rint(t[:,None]*200).astype(int)+k]
        curve=np.minimum(table,np.percentile(table,99.5)).mean(axis=0)
        c=np.convolve(curve,np.ones(9)/9,'same')
        peak=int(np.argmax(c))
        ratio=c[peak]/max(1,np.median(c))
        # The sound arrives just after contact. Peak energy lags the onset by another few ms.
        if ratio>=1.5: anchors.append([float(np.mean(t)),k[peak]/200-.035,round(float(ratio),2)])
    if len(anchors)<3: raise ValueError('Weak shot/audio match. Supply verified offsets or use motion mode.')
    x,y,_=np.array(anchors).T
    slope=np.median([(y[j]-y[i])/(x[j]-x[i]) for i in range(len(x)) for j in range(i+1,len(x))])
    b=np.median(y-slope*x)
    if np.max(np.abs(y-b-slope*x))>.12 or abs(slope)>.001:
        raise ValueError('Unstable clock fit. Inspect edits and sync contiguous sections independently.')
    return float(b),float(slope),anchors

def swing(args,dur):
    raw=json.loads(args.shots.read_text())
    rows=raw['data'] if isinstance(raw,dict) else raw
    if isinstance(raw,dict) and raw.get('meta',{}).get('total_items',0)>len(rows):
        raise ValueError('Incomplete shot file')
    zero=datetime.fromisoformat(args.origin.replace('Z','+00:00'))
    time=lambda s:(datetime.fromisoformat(s['started_at'].replace('Z','+00:00'))-zero).total_seconds()
    visible=[s for s in rows if not s.get('hidden')]
    target=[time(s) for s in visible if s['player']==args.player]
    if args.offset is None:
        b,m,anchors=fit(target,signals(args.wav or args.video),args.radius)
    else: b,m,anchors=args.offset,args.drift/3600,[]
    grouped=defaultdict(list)
    for s in sorted(visible,key=time):
        v=time(s)*(1+m)+b
        kind=s['hit_type']
        if kind=='ground_stroke' and s.get('hit_wing') in ('right','left'):
            kind='forehand' if s['hit_wing']==args.hand else 'backhand'
        if s.get('shot_type')=='return' and kind in ('forehand','backhand'):
            kind+=' return'
        grouped[s['pid']].append(dict(id=s['sid'],t=round(v,3),focus=s['player']==args.player,
            kind=kind if s['player']==args.player else 'partner'))
    rallies=[]
    for pid,shots in grouped.items():
        if len(shots)==1 and next(s['hit_type'] for s in visible if s['sid']==shots[0]['id'])=='feed': continue
        if shots[0]['t']<0 or shots[-1]['t']>=dur: continue
        if not any(s['focus'] for s in shots) and not args.all_players: continue
        a=max(0,shots[0]['t']-args.lead)
        z=min(dur,shots[-1]['t']+args.tail)
        if rallies and rallies[-1]['end']>a:
            mid=(rallies[-1]['shots'][-1]['t']+shots[0]['t'])/2
            rallies[-1]['end']=min(rallies[-1]['end'],round(mid,3))
            a=max(a,mid)
        rallies.append(dict(id=pid,start=round(a,3),end=round(z,3),shots=shots))
    return rallies,dict(method='SwingVision shot groups',offset=b,drift_per_hour=m*3600,anchors=anchors,
                    player=args.player,hand=args.hand,source_shots=len(visible))

def segment(path,dur,proxy,mode,crop):
    preset=tv.MODE_PRESETS[mode]
    w,h=384,216
    stream=None
    if proxy: fh=proxy.open('rb')
    else:
        stream=sp.Popen(['ffmpeg','-v','error','-nostdin','-i',str(path),'-an','-vf','fps=4,scale=384:216:flags=fast_bilinear,format=gray','-f','rawvideo','-'],stdout=sp.PIPE)
        fh=stream.stdout
    scores=[];prev=None
    with fh:
        while True:
            buf=fh.read(w*h)
            if not buf: break
            frame=np.frombuffer(buf,np.uint8).reshape(h,w)
            roi=tv.crop_frame(frame,crop)
            cur=cv2.GaussianBlur(roi,(7,7),0)
            # Downweight global motion on cameras that pan with the player.
            if prev is not None:
                delta=cv2.absdiff(cur,prev)
                scores.append(max(0,float(delta.mean())-.7*float(np.median(delta))))
            else: scores.append(0.)
            prev=cur
    if stream and stream.wait(): raise RuntimeError('decoding failed')
    if abs(len(scores)/4-dur)>2: raise ValueError('incomplete motion stream')
    sm=tv.smooth(scores,round(4*preset['smooth_seconds']))
    th=tv.auto_threshold(sm,preset['sensitivity'])
    cuts=tv.intervals_from_activity([{'time':i/4} for i in range(len(sm))],[x>=th and x>0 for x in sm],dur,
                                    preset['min_duration'],preset['merge_gap'],preset['pad'])
    return [dict(id=i,start=a,end=b,shots=[]) for i,(a,b) in enumerate(cuts,1)],dict(method='motion candidates',threshold=th,mode=mode)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('video',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--shots',type=Path);p.add_argument('--origin',help='UTC of frame zero in local video')
    p.add_argument('--player',choices=['guest','host']);p.add_argument('--hand',choices=['right','left'])
    p.add_argument('--all-players',action='store_true');p.add_argument('--wav',type=Path)
    p.add_argument('--offset',type=float,help='add to raw shot seconds');p.add_argument('--drift',type=float,default=0,help='seconds per hour')
    p.add_argument('--radius',type=float,default=4)
    p.add_argument('--lead',type=float,default=2.1);p.add_argument('--tail',type=float,default=1.8)
    p.add_argument('--mode',choices=list(tv.MODE_PRESETS),default='rally')
    p.add_argument('--crop',type=tv.parse_crop);p.add_argument('--proxy',type=Path)
    a=p.parse_args()
    if a.shots and not (a.origin and a.hand and a.player):p.error('shot mode needs --origin --hand --player')
    sp.run([sys.executable,str(ROOT/'lib/ffmpeg/probe.py'),str(a.video),'--compact'],check=True)
    dur=tv.ffprobe(a.video)['duration_seconds']
    cuts,log=swing(a,dur) if a.shots else segment(a.video,dur,a.proxy,a.mode,a.crop)
    if not cuts:sys.exit('No intervals found. Check alignment, shot labels and crop.')
    with a.out.open('x') as f: json.dump(dict(source=a.video.name,duration=dur,alignment=log,clips=cuts),f,indent=1)
    print(log,len(cuts),'intervals,',round(sum(c['end']-c['start'] for c in cuts),2),'seconds')
