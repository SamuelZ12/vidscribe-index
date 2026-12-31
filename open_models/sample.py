"""Give every model the same pictures: at most 256 evenly spaced frames, 2 per second at most, real timing kept, original audio kept."""
import json,subprocess,concurrent.futures as cf
from fractions import Fraction
from pathlib import Path
R=Path.home()/'vi';out=R/'sampled';out.mkdir(exist_ok=True);BUD=117440512
def one(x):
    v=x['video_id'];o=out/(v+'.mp4')
    if o.exists():return
    src=R/'videos'/(v+'.mp4')
    p=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,duration:format=duration','-of','json',src]))
    s=p['streams'][0];d=float(s.get('duration') or p['format']['duration'])
    r=min(Fraction(2),Fraction(255)/Fraction(d).limit_denominator(1000));n=min(256,int(d*r)+1)
    area=min(BUD/n,1280*720);tmp=out/(v+'.part.mp4')
    vf=f"fps={r.numerator}/{r.denominator},scale=w='2*floor(iw*min(1,sqrt({area:.0f}/(iw*ih)))/2)':h='2*floor(ih*min(1,sqrt({area:.0f}/(iw*ih)))/2)':flags=lanczos,setsar=1"
    c=subprocess.run(['ffmpeg','-v','error','-y','-threads','4','-i',src,'-map','0:v:0','-map','0:a:0?','-vf',vf,'-c:v','libx264','-crf','12','-g','1','-bf','0','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k',tmp],capture_output=True,text=True)
    if c.returncode:print('FAIL',x['item_id'],c.stderr[-300:],flush=True);return
    q=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=nb_read_frames,width,height,r_frame_rate,duration','-of','json',tmp]))['streams'][0]
    if int(q['nb_read_frames'])>256 or abs(int(q['nb_read_frames'])-n)>2:print('CHECK',x['item_id'],d,n,q,flush=True)
    tmp.rename(o)
items=json.load(open(R/'items.json'))
with cf.ThreadPoolExecutor(6) as ex:list(ex.map(one,sorted(items,key=lambda x:x['duration_s'])))
print('SAMPLED',len(list(out.glob('*.mp4')))-len(list(out.glob('*.part.mp4'))),flush=True)
