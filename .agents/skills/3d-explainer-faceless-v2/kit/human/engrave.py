"""the moving face as a banknote engraving"""
import numpy as np, os
from PIL import Image, ImageFilter
from concurrent.futures import ProcessPoolExecutor
os.makedirs('clips/engr',exist_ok=True); N=900; yy,xx=np.mgrid[0:N,0:N]/1.0
def one(i):
    im=Image.open(f'clips/face/{i:04d}.jpg').convert('L').resize((N,N),Image.LANCZOS); g=np.asarray(im,float)/255; bl=np.asarray(im.filter(ImageFilter.GaussianBlur(5)),float)/255; g=np.clip(g+1.1*(g-bl),0,1); g=np.clip((g-.03)/.62,0,1)**.62; c=bl*26; a=np.sin(2*np.pi*(yy+c+10*np.sin(xx/95))/8.6); b=np.sin(2*np.pi*(xx*.62+yy*.78+c)/8.6); v=g+.27*a*(1-.5*g)+.17*b*np.clip(.62-g,0,1)*1.6; v=1/(1+np.exp(-(v-.50)*11)); P=np.array([206,212,190.]); I=np.array([38,58,44.]); o=I+(P-I)*v[...,None]; Image.fromarray(np.clip(o,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(.6)).save(f'clips/engr/{i:04d}.jpg',quality=90)
if __name__=='__main__':
    with ProcessPoolExecutor(8) as e: list(e.map(one,range(1,103)))
    print(len(os.listdir('clips/engr')))
