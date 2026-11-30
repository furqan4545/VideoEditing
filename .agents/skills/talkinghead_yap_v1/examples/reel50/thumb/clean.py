import cv2,numpy as np
im=cv2.imread('atlas.jpg');m=np.zeros(im.shape[:2],np.uint8)
for x0,x1,y0,y1 in [(598,644,2070,2680),(545,640,2068,2110),(878,914,2110,2680),(955,1000,2195,2680),(905,1000,2195,2235),(30,66,2180,2680),(20,90,2175,2205),(676,770,2050,2150),(1050,1140,2120,2215),(1660,1700,2480,2620)]: m[y0:y1,x0:x1]=255
# only the dark thin things inside those boxes
g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,np.ones((41,41)))
mm=((m>0)&(bh>9)).astype(np.uint8)*255;mm=cv2.dilate(mm,np.ones((9,9)))
small=cv2.resize(im,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);ms=cv2.resize(mm,(small.shape[1],small.shape[0]),interpolation=cv2.INTER_NEAREST)
fix=cv2.resize(cv2.inpaint(small,ms,9,cv2.INPAINT_TELEA),(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC)
a=cv2.GaussianBlur(mm.astype(np.float32)/255,(0,0),3)[...,None];cv2.imwrite('atlas_clean.png',(im*(1-a)+fix*a).astype(np.uint8))
