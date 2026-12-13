import subprocess
import os
S = os.environ.get('WORK', os.getcwd()).rstrip('/') + '/'
peak={'amongus':.951,'whoosh_clip':.097,'wind':.272,'swoosh_deep':.167,'swoosh_warm':.252,'boom_short':.076,'chime':.036,'pop':.098,'boom_punchy':.012,'question':.049,'vine':.017,'gear_soft':0,'ratchet':0,'flash':.169,'typing':0,'click':.192,'xylo':.255}
ev=[(0.05,'swoosh_deep',-2),(0.2,'boom_short',-6)]
ev+=[(0.55+0.1*k,'pop',-9) for k in range(5)]
ev+=[(1.3,'whoosh_clip',-7)]
zooms=[4.73,8.00,12.41,19.83,22.82,27.60,31.34,37.38,43.38,48.03,53.60,55.89,59.31,67.27,70.25,73.63,77.05,82.56]
ev+=[(8.63,'chime',-3),(8.63,'wind',-4),(8.70,'boom_punchy',-8),(13.2,'chime',-3),(13.2,'wind',-4),(13.27,'boom_punchy',-8)]
ev+=[(48.22,'wind',-2),(48.22,'boom_short',-5)]
ev+=[(4.85,'swoosh_warm',-6),(53.75,'pop',-3),(54.6,'pop',-3),(56.05,'pop',-3),(58.4,'whoosh_clip',-6)]
ev+=[(35.9,'swoosh_warm',-4),(35.95,'pop',-5)]
ev+=[(78.74,'pop',-4),(78.8,'question',-2),(79.35,'xylo',-4),(79.9,'gear_soft',-3),(80.4,'ratchet',-5),(81.2,'gear_soft',-3),(81.9,'ratchet',-5)]
ev+=[(84.3,'flash',-2),(84.4,'vine',-4),(86.82,'click',-4),(87.02,'typing',-4),(87.3,'typing',-5),(87.67,'pop',-5)]
for z in zooms:
    if all(abs(z-t)>0.4 for t,_,_ in ev): ev.append((z,'whoosh_clip',-10))
args=['ffmpeg','-v','error','-y','-i',S+'in.mp4']
fl=[]
for i,(t,n,db) in enumerate(ev):
    args+=['-i',S+f'sfx/{n}.m4a']
    d=max(0,int((t-peak[n])*1000))
    fl.append(f'[{i+1}:a]aresample=44100,aformat=channel_layouts=stereo,volume={db-12}dB,adelay={d}|{d}[s{i}]')
fl.append('[0:a]aresample=44100,aformat=channel_layouts=stereo,highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,asplit=2[m][sc]')
fl.append(''.join(f'[s{i}]' for i in range(len(ev)))+f'amix=inputs={len(ev)}:normalize=0,apad[fx]')
fl.append('[fx][sc]sidechaincompress=threshold=0.05:ratio=10:attack=15:release=350:makeup=1[fxd]')
k=len(ev)+1; args+=['-i',S+'sfx/amongus.m4a']; d=int((68.05-.951)*1000)
fl.append(f'[{k}:a]aresample=44100,aformat=channel_layouts=stereo,volume=-11dB,afade=t=out:st=2.6:d=1.4,adelay={d}|{d}[au]')
fl.append('[m][fxd][au]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95[a]')
args+=['-filter_complex',';'.join(fl),'-map','[a]','-c:a','pcm_s16le',S+'mix.wav']
subprocess.run(args,check=True); print(len(ev))
