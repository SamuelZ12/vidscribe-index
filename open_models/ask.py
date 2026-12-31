"""ask.py MODEL SET [--attempts N] [--limit N] [--transcript]: ask every Video-Index question, one JSON per answer."""
import argparse,concurrent.futures as cf,json,random,re,time
from pathlib import Path
from openai import APIConnectionError,InternalServerError,OpenAI
a=argparse.ArgumentParser();a.add_argument('model');a.add_argument('set');a.add_argument('--attempts',type=int,default=3);a.add_argument('--only',type=int);a.add_argument('--limit',type=int);a.add_argument('--workers',type=int,default=4);a.add_argument('--transcript',action='store_true');a.add_argument('--audio',action='store_true');a.add_argument('--extra',default='{}');a.add_argument('--items',default='items.json')
o=a.parse_args();extra=json.loads(o.extra)
ROOT=Path.home()/'vi';out=ROOT/'runs'/o.set;out.mkdir(parents=True,exist_ok=True)
L='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
c=OpenAI(base_url='http://127.0.0.1:8000/v1',api_key='x',timeout=1800,max_retries=0)
items=json.loads((ROOT/o.items).read_text());random.Random(20261121).shuffle(items)
if o.limit:items=items[:o.limit]
def parse(t,n):
    t=(t or '').split('</think>')[-1]
    m=re.findall(r'(?i)answer\s*(?:is)?\s*[:\-]?\s*\**\s*\(?([A-Z])\b',t) or re.findall(r'^\W*([A-Z])\b(?:\W|$)',t.strip())
    x=m[-1].upper() if m else None
    return x if x and x in L[:n] else None
def one(job):
    i,k=job;p=out/f"{i['item_id'].replace('/','_')}.{k}.json"
    if p.exists():return
    q=i['question']+'\n\n'+'\n'.join(f'{l}. {t}' for l,t in zip(L,i['options']))
    pre=''
    if o.transcript:
        t=(ROOT/'transcripts'/(i['video_id']+'.txt')).read_text().strip()
        pre='Transcript of the video, with timestamps:\n'+(t or '(no speech)')+'\n\n'
    v={'url':'file://'+str(ROOT/'sampled'/(i['video_id']+'.mp4'))}
    if o.audio:v['use_audio']=i['has_audio']
    msg=[{'role':'user','content':[{'type':'video_url','video_url':v},{'type':'text','text':pre+'Watch the video and answer the question.\n\n'+q+'\n\nEnd with "Answer: " and the letter.'}]}]
    s=time.time();r=dict(item_id=i['item_id'],attempt=k,model=o.model,set=o.set)
    try:
        x=c.chat.completions.create(model=o.model,messages=msg,seed=k,**{**extra})
        t=x.choices[0].message.content;an=parse(t,len(i['options'])) if x.choices[0].finish_reason=='stop' else None
        r|=dict(status='ok' if an else 'no_answer',answer=an,text=t,finish=x.choices[0].finish_reason,usage=x.usage.model_dump())
    except (APIConnectionError,InternalServerError) as e:print('SERVER_LOST',i['item_id'],k,e,flush=True);return
    except Exception as e:r|=dict(status='error',answer=None,error=str(e)[:1500])
    r['seconds']=time.time()-s;p.write_text(json.dumps(r,ensure_ascii=False))
    print(i['item_id'],k,r['status'],r['answer'],round(r['seconds'],1),(r.get('usage')or{}).get('prompt_tokens'),(r.get('usage')or{}).get('completion_tokens'),(r.get('error')or'')[:200],flush=True)
with cf.ThreadPoolExecutor(o.workers) as ex:list(ex.map(one,[(i,k) for k in ([o.only] if o.only else range(1,o.attempts+1)) for i in items]))
print('SET_DONE',o.set,flush=True)
