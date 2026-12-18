"""Publish a local session review without a server or remote dependencies."""
from pathlib import Path
import json,argparse,re
ROOT=Path(__file__).resolve().parents[1]
def build(d,notes,prior):
    doc=json.loads((d/'index.json').read_text(encoding="utf-8-sig"))
    config=json.loads(notes.read_text(encoding="utf-8-sig"))
    # A clip-only review still needs these collections to initialize the player.
    config.setdefault("scores", {})
    config.setdefault("drills", [])
    if config.get("source") and not re.fullmatch(r"https://swing\.vision/matches/[A-Za-z0-9_-]+/?",config["source"]):
        raise ValueError("Use a plain SwingVision match URL without credentials or query parameters, or omit source")
    def media(name):
        if not name or Path(name).is_absolute() or "\\" in name or ":" in name:
            raise ValueError("Use a local relative media path with forward slashes")
        file=(d/name).resolve()
        if not file.is_relative_to(d.resolve()) or not file.is_file() or file.stat().st_size==0:raise ValueError(f'Missing local asset {name}')
    if config.get('continuous'):media(config['continuous'])
    for c in doc['clips']: media(c['file'])
    for part in config.get('features',[]):
        media(part['file'])
        if part.get('poster'):media(part['poster'])
    for entry in config.get('images',[]):media(entry['file'])
    summary={k:config[k] for k in ('date','player','context','scores','focus','drills','sample','metrics') if k in config}
    summary['version']=1
    if prior:
        last=json.loads(prior.read_text(encoding="utf-8-sig"))
        if last['player']!=summary['player'] or last.get('version')!=1:raise ValueError('Choose a matching player and rubric')
        config['previous']={'date':last['date'],'scores':last['scores'],'context':last['context']}
    source=(ROOT/'assets/viewer.html').read_text(encoding="utf-8-sig")
    data=json.dumps(dict(config=config,clips=doc['clips'],duration=doc['duration']),ensure_ascii=False,allow_nan=False).replace('<',r'\u003c')
    (d/'Review.html').write_text(source.replace('/*SESSION*/null',data),encoding='utf-8')
    (d/'tennis-progress.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path);p.add_argument('notes',type=Path)
    p.add_argument('--previous',type=Path)
    a=p.parse_args();build(a.folder,a.notes,a.previous)
