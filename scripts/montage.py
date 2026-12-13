"""Find candidate musical attacks, render prepared photos, or check timing."""
import subprocess as sp
import json,sys,shutil
from pathlib import Path
import numpy as np

def read(*cmd):
    return sp.check_output(list(map(str,cmd)))

def attacks(path):
    from scipy.signal import stft,find_peaks
    x=np.frombuffer(read('ffmpeg','-v','error','-i',path,'-af','aresample=16000:first_pts=0','-ac','1','-f','f32le','-'),'<f4')
    if len(x)<640: raise ValueError('audio too short')
    _,time,z=stft(x,16000,nperseg=640,noverlap=560)
    strength=np.maximum(np.diff(abs(z)**.65,axis=1),0).sum(0)
    peak=strength.max()
    print('second,relative_attack')
    if peak:
        for i in find_peaks(strength,distance=22,prominence=.065*peak)[0]:
            print(f'{time[i]:.3f},{strength[i]/peak:.3f}')

def check(path,frames,fps):
    info=json.loads(read('ffprobe','-v','error','-show_streams','-of','json',path))['streams']
    for kind in ('video','audio'):
        ch=next(s for s in info if s['codec_type']==kind)
        if abs(float(ch['duration'])-frames[-1]/fps)>1.1/fps:
            raise ValueError(kind+' duration mismatch')
        if kind=='video' and abs(float(ch['avg_frame_rate'].split('/')[0])/float(ch['avg_frame_rate'].split('/')[1])-fps)>.001:
            raise ValueError('fps mismatch')
    raw=read('ffmpeg','-v','error','-i',path,'-vf','scale=128:72','-pix_fmt','gray','-f','rawvideo','-')
    a=np.frombuffer(raw,np.uint8).reshape(-1,72,128)
    if len(a)!=frames[-1]: raise ValueError('frame count mismatch')
    d=np.abs(np.diff(a.astype(np.int16),axis=0)).mean((1,2))
    weak=[int(i) for i in frames[1:-1] if d[i-1]<6]
    print(json.dumps(dict(shots=len(frames)-1,frames=len(a),seconds=len(a)/fps,inspect_low_contrast_cuts=weak)))
    print('shot,start_frame,start_sec,frames')
    for i,(l,r) in enumerate(zip(frames,frames[1:])):
        print(f'{i+1},{l},{l/fps:.4f},{r-l}')

def render(plan,file,output,frames,fps):
    width,height=plan.get('size',[1920,1080])
    root=file.parent
    start=float(plan.get('offset',0))
    dur=frames[-1]/fps
    if start<0 or min(width,height)<2 or width%2 or height%2: raise ValueError('bad offset or size')
    shots=plan['shots']
    if len(shots)+1!=len(frames): raise ValueError('one shot per interval')
    audio=root/plan['audio']
    for src in [audio]+[root/s['file'] for s in shots]:
        if not src.is_file(): raise FileNotFoundError(src)
    size=f'{width}x{height}'
    enc=['ffmpeg','-nostdin','-v','error','-n','-f','rawvideo','-pix_fmt','yuv420p','-s',size,'-r',str(fps),'-i','-','-i',str(audio),'-map','0:v','-map','1:a:0','-af',f'aresample=async=1:first_pts=0,atrim=start={start}:duration={dur},asetpts=PTS-STARTPTS,afade=t=out:st={max(0,dur-.15)}:d=0.15','-c:a','aac','-b:a','256k','-c:v','libx264','-threads','4','-crf','16','-preset','fast','-movflags','+faststart',str(output)]
    if output.exists(): raise FileExistsError(output)
    with sp.Popen(enc,stdin=sp.PIPE) as p:
        for shot,n in zip(shots,np.diff(frames)):
            vf=f'scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},setsar=1'
            if 'end' in shot:
                x,y,z=map(float,shot['end'])
                hold,stop=shot.get('move',[.1,.8])
                if not(0<=x<=1 and 0<=y<=1 and 1<=z<=10 and 0<=hold<stop<=1): raise ValueError('bad camera')
                u=f'clip((on/{max(1,n-1)}-{hold})/{stop-hold},0,1)'
                vf+=f",scale=iw*2:ih*2,format=yuv444p,zoompan=z='exp(log({z})*({u})*({u})*(3-2*({u})))':x='(iw-iw/zoom)*{x}':y='(ih-ih/zoom)*{y}':d={n}:s={size}:fps={fps}"
            if shot.get('title'):
                import tempfile
                with tempfile.TemporaryDirectory() as place:
                    title=Path(place)/'title.txt'
                    title.write_text(shot['title'],encoding='utf8')
                    color='0x19191c' if shot.get('dark') else '0xfffaf2'
                    shadow='white' if shot.get('dark') else 'black'
                    vf+=f",drawtext=fontfile=font.otf:textfile=title.txt:expansion=none:fontsize={round(height*.062)}:fontcolor={color}:borderw=1:bordercolor={color}@0.48:shadowcolor={shadow}@0.42:shadowy=2:x=(w-text_w)/2:y=h*0.412-text_h/2"
                    shutil.copyfile(root/plan["font"],Path(place)/"font.otf")
                    emit(p,root/shot['file'],vf,place,n,width,height,'end' in shot)
            else: emit(p,root/shot['file'],vf,None,n,width,height,'end' in shot)
        p.stdin.close()
        if p.wait(): raise RuntimeError('encoding failed')

def emit(p,src,vf,cwd,n,w,h,moving):
    cmd=['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','2','-i',str(src.resolve()),'-vf',vf,'-frames:v',str(n if moving else 1),'-pix_fmt','yuv420p','-f','rawvideo','-']
    with sp.Popen(cmd,cwd=cwd,stdout=sp.PIPE) as reader:
        for _ in range(n if moving else 1):
            frame=reader.stdout.read(w*h*3//2)
            if len(frame)!=w*h*3//2: raise ValueError('short read '+str(src))
            for _ in range(1 if moving else n): p.stdin.write(frame)
        if reader.wait(): raise RuntimeError('source failed')

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='attacks': attacks(sys.argv[2])
    elif mode in ('check','render'):
        path=Path(sys.argv[2]).resolve()
        plan=json.loads(path.read_text(encoding='utf8'))
        fps=int(plan.get('fps',30))
        frames=plan['frames'] if 'frames' in plan else [round(fps*t) for t in plan['cuts']]
        if fps<1 or len(frames)<2 or frames[0]!=0 or any(type(x)!=int for x in frames) or min(np.diff(frames))<1: raise ValueError('invalid timeline')
        out=Path(sys.argv[3])
        if mode=='render': render(plan,path,out,frames,fps)
        check(out,frames,fps)
    else: raise SystemExit('attacks AUDIO | render PLAN NEW.mp4 | check PLAN VIDEO')
