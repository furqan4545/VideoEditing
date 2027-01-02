# Film-ready images from the real captures (run in full/capture)
from PIL import Image
import json
O='../comp/img/'
q=dict(quality=93,subsampling=0)
im=Image.open('clean_3.png').convert('RGB')          # 540 css wide at 4x
c=lambda v:int(round(v*4))
# the trial price is shown in Korean won because of where this Mac is: that one row is taken out, the rest is untouched
def cut(im,y0,y1):
    o=Image.new('RGB',(im.width,im.height-c(y1-y0))); o.paste(im.crop((0,0,im.width,c(y0))),(0,0)); o.paste(im.crop((0,c(y1),im.width,im.height)),(0,c(y0))); return o
print('rows/lines near trial:')
px=im.load()
ys=[y/4 for y in range(c(1500),c(1720)) if sum(px[1000,y])>150 and sum(px[2000,y])>150]
print(ys[:20])
im=cut(im,1561,1628); im=im.crop((0,0,2160,c(1760))); im.save(O+'shop.jpg',**q)
im.crop((0,0,4,im.height)).resize((8,im.height)).save(O+'shop_l.png'); im.crop((2156,0,2160,im.height)).resize((8,im.height)).save(O+'shop_r.png')
for i in (0,1): Image.open(f'shop_c_{i}.png').convert('RGB').save(O+f'shop_pre{i}.jpg',**q)
for i in (0,1): Image.open(f'g{i}.png').convert('RGB').save(O+f'g{i}.jpg',**q)
Image.open('serp_light.png').convert('RGB').save(O+'serp.jpg',**q)
for n in ('tuts','themeisle','wpshout','oberlo','found_half','gdocs'):
    Image.open(f'web/{n}.png').convert('RGB').resize((1620,2880),Image.LANCZOS).save(O+n+'.jpg',**q)
A='../assets/photos/'
def crop(n,box,size,out):
    i=Image.open(A+n+'.jpg').convert('RGB'); w,h=i.size; i.crop((int(box[0]*w),int(box[1]*h),int(box[2]*w),int(box[3]*h))).resize(size,Image.LANCZOS).save(O+out,**q)
for n in ('smiling-cafe-owner','a-man-in-denim-apron-smiles-for-the-camera','local-store-owner-stands-proud','welcome-to-my-business','proud-business-owner-sits-and-smiles','woman-sits-at-her-laptop-with-a-rack-of-clothes-behind-her','bride-groom-play-at-wedding','shipping-boxes-on-trolly-close-up','person-sitting-with-large-cardboard-boxes','cookies-cooling','a-stack-of-cookies-and-a-glass-of-milk','cookie-towers-stacked-on-a-wooden-table','cookie-prep'):
    print(n,Image.open(A+n+'.jpg').size)
