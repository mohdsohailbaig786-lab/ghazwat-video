"""New, additive Shorts renderer. Never overwrites release assets."""
import json, subprocess as sp, re, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
O=Path('shorts-output'); O.mkdir(exist_ok=True)
def run(a): return sp.run(list(map(str,a)),check=True,capture_output=True,text=True)
def probe(p): return json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p]).stdout)
chap=json.loads(Path('shorts-input/reviewed-metadata.json').read_text())['chapters']
slugs=['badr','banu-qaynuqa','uhud','banu-nadir','khandaq','banu-qurayzah','hudaybiyyah','khaybar','fath-makkah','hunain','taif','tabuk']
keys=['Ghazwa-e-Badr','Banu Qaynuqa','Ghazwa-e-Uhud','Banu Nadir','Khandaq / Ahzab','Banu Qurayza','Sulh-e-Hudaybiyyah','Ghazwa-e-Khaybar','Fath-e-Makkah','Ghazwa-e-Hunain','Muhasara-e-Taif','Ghazwa-e-Tabuk']
src='shorts-input/reviewed-Islam-ke-Ghazwat.mp4'
report=[]
for i,(slug,key) in enumerate(zip(slugs,keys),1):
 c=next(c for c in chap if c['kind']=='scene' and c['title'].startswith(key))
 nominal=float(c['start']); end=float(c['end']); lo=max(0,nominal-12)
 log=run(['ffmpeg','-hide_banner','-ss',lo,'-t',24,'-i',src,'-vn','-af','silencedetect=noise=-32dB:d=0.35','-f','null','-']).stderr
 pauses=[lo+float(x) for x in re.findall(r'silence_end: ([0-9.]+)',log)]
 pauses=[p for p in pauses if abs(p-nominal)<=12 and p<end-20]
 if not pauses: raise RuntimeError('No natural pause near '+key+'; manual review needed')
 start=max(0,min(pauses,key=lambda p:abs(p-nominal))-0.08)
 duration=min(90,end-start)
 if duration<20:
  report.append(dict(chapter=key,skipped=True,duration=duration)); continue
 title=c['title'].replace('Banu Qurayza','Banu Qurayzah')
 im=Image.new('RGBA',(1080,1920)); d=ImageDraw.Draw(im)
 d.rounded_rectangle((45,1580,1035,1810),radius=24,fill=(0,50,33,215))
 lines=textwrap.wrap(title,32)
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',42)
 for j,line in enumerate(lines): d.text((540,1610+j*56),line,font=font,fill=(232,198,103,255),anchor='mt')
 small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',30)
 d.text((540,1760),'Fikr-e-Akhirat',font=small,fill=(232,198,103,255),anchor='mt')
 overlay=O/f'overlay-{i:02}.png'; im.save(overlay)
 out=O/f'short-{i:02}-{slug}.mp4'
 fade=duration-1
 filt=f"[0:v]crop=450:800:(iw-450)/2:140+20*sin(t/15),scale=1080:1920,setsar=1,fps=25[v];[v][1:v]overlay=0:0,fade=t=out:st={fade}:d=1,format=yuv420p[vout]"
 bitrate=int(15_000_000*8/duration)-100000
 for attempt in range(3):
  run(['ffmpeg','-v','error','-y','-ss',f'{start:.6f}','-i',src,'-loop','1','-i',overlay,'-t',f'{duration:.6f}','-filter_complex',filt,'-map','[vout]','-map','0:a:0','-af',f'afade=t=out:st={fade}:d=1','-c:v','libx264','-preset','fast','-b:v',bitrate,'-maxrate',bitrate,'-bufsize',bitrate*2,'-pix_fmt','yuv420p','-r','25','-threads','2','-c:a','aac','-b:a','80k','-movflags','+faststart',out])
  if out.stat().st_size<17_000_000: break
  bitrate=int(bitrate*.82)
 p=probe(out); v=next(s for s in p['streams'] if s['codec_type']=='video'); a=next(s for s in p['streams'] if s['codec_type']=='audio')
 assert out.stat().st_size<17_000_000 and (v['width'],v['height'])==(1080,1920)
 assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and a['codec_name']=='aac'
 assert v['r_frame_rate']=='25/1' and 20<=float(p['format']['duration'])<=90.1
 run(['ffmpeg','-v','error','-y','-ss',3,'-i',out,'-frames:v','1',O/f'sample-{i:02}-{slug}.jpg'])
 report.append(dict(file=out.name,title=title,nominal_start=nominal,start=start,duration=p['format']['duration'],bytes=out.stat().st_size,width=1080,height=1920,pause_alignment='Nearest detected silence end within 12s; listen before upload'))
 (O/'shorts-validation.json').write_text(json.dumps(report,indent=2))
 print(json.dumps(report[-1]),flush=True)
