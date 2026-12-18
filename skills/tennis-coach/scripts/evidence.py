"""Inspect original frames around reviewed strokes. Contact is supplied, never inferred from a peak alone."""
import sys,json,subprocess as sp,csv,argparse
from pathlib import Path
import numpy as np,cv2
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'lib/strokes/scripts'))
import analyze_video as rate
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('video',type=Path);p.add_argument('labels',type=Path,help='CSV with side_seconds and stroke')
    p.add_argument('out',type=Path)
    p.add_argument('--hand',choices=['right','left'],required=True)
    p.add_argument('--crop',help='width:height:x:y in input pixels')
    p.add_argument('--no-pose',action='store_true')
    a=p.parse_args()
    if a.crop and (len(a.crop.split(':'))!=4 or not all(x.isdigit() for x in a.crop.split(':'))):p.error('invalid crop')
    a.out.mkdir(parents=True,exist_ok=True)
    backend=None if a.no_pose else rate.PoseBackend()
    if backend and not backend.kind:print('Review images only.',backend.error);backend=None
    report=[]
    for row in csv.DictReader(a.labels.open(encoding='utf-8-sig')):
        t=float(row['side_seconds'])
        if t<0.81: raise ValueError('need 0.81 s lead for this strip')
        fn=a.out/f'{t:.3f}.jpg'
        vf='fps=30,'+('crop='+a.crop+',' if a.crop else '')+'scale=560:560:force_original_aspect_ratio=decrease,pad=560:560:(ow-iw)/2:(oh-ih)/2'
        data=sp.check_output(['ffmpeg','-nostdin','-loglevel','error','-threads','2','-ss',str(t-.80),'-i',str(a.video),
               '-t','1.80','-vf',vf,'-an','-f','rawvideo','-pix_fmt','bgr24','-'])
        seq=np.frombuffer(data,np.uint8).reshape(-1,560,560,3)
        if len(seq)<45:raise ValueError(f'too few frames around {t}')
        info=None
        if backend:
            frames=[{'f':k,'pose':backend.detect(x)} for k,x in enumerate(seq) if k%2==0]
            info=rate.swing_metrics(frames,30,a.hand,24)
        cells=[]
        for k in [9,19,24,30,40]:
            cell=cv2.resize(seq[k],(320,320),interpolation=cv2.INTER_AREA)
            cell=cv2.copyMakeBorder(cell,0,36,0,0,cv2.BORDER_CONSTANT,value=(48,39,16))
            cv2.putText(cell,f'{t+(k-24)/30:.2f} s',(9,345),cv2.FONT_HERSHEY_SIMPLEX,.60,(219,241,242),1,cv2.LINE_AA)
            cells.append(cell)
        if not cv2.imwrite(str(fn),np.hstack(cells),[cv2.IMWRITE_JPEG_QUALITY,94]):raise OSError(fn)
        report.append(dict(side_seconds=t,stroke=row['stroke'],strip=fn.name,pose=info))
        print(fn.name,row['stroke'],info['pose_quality'] if info else 'visual',flush=True)
    with (a.out/'evidence.json').open('w') as f:
        json.dump(report,f,indent=1,default=lambda x:x.item() if hasattr(x,'item') else list(x))
if __name__=='__main__':main()
