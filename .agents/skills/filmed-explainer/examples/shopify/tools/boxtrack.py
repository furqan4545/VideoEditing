import cv2,numpy as np,json,glob
fs=sorted(glob.glob('box/*.jpg')); g0=cv2.cvtColor(cv2.imread(fs[0]),cv2.COLOR_BGR2GRAY)
mask=np.zeros_like(g0); mask[1000:1450,670:1770]=255
acc=np.eye(3); out=[acc[:2].ravel().tolist()]; prev=g0
for f in fs[1:]:
    g=cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2GRAY)
    p=cv2.goodFeaturesToTrack(prev,300,.01,12,mask=mask); q,s,_=cv2.calcOpticalFlowPyrLK(prev,g,p,None,winSize=(31,31)); ok=s.ravel()==1
    M,_=cv2.estimateAffinePartial2D(p[ok],q[ok],method=cv2.RANSAC,ransacReprojThreshold=2)
    acc=np.vstack([M,[0,0,1]])@acc; out.append(acc[:2].ravel().tolist()); prev=g
json.dump([[round(v,5) for v in o] for o in out],open('box_track.json','w'))
print(len(out),[[round(out[i][2]),round(out[i][5]),round(out[i][0],3)] for i in range(0,len(out),25)])
from PIL import Image
s=Image.new('RGB',(3*460,560))
for i,k in enumerate(('face','sift','box')): s.paste(Image.open(f'{k}/0060.jpg').resize((450,540)),(i*460,0))
s.save('/private/tmp/claude-501/s/119194323211/scratchpad/col.jpg',quality=90)
