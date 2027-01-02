import sys
from PIL import Image
L=[Image.open(p).convert('RGB') for p in sys.argv[2:]]; h=max(i.height for i in L); S=Image.new('RGB',(sum(i.width for i in L),h)); x=0
for i in L: S.paste(i,(x,0)); x+=i.width
S.save(sys.argv[1],quality=92)
