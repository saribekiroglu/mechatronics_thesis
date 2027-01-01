import os; from PIL import Image
def sv(im,n,w=None):
    im=im.convert('RGB')
    if w and im.width>w: im=im.resize((w,im.height*w//im.width),Image.LANCZOS)
    im.save(f'web/a/{n}.jpg',quality=92,subsampling=0)
sv(Image.open('ex1-000.png').crop((300,100,1160,670)),'sim')
sv(Image.open('sch-38.png').crop((395,400,4570,3375)),'sch',2600)
sv(Image.open('hyd-1.png').crop((90,300,4870,1790)),'hyd',2800)
sv(Image.open('mat12-12.png').crop((500,390,2060,1080)),'mat')
sv(Image.open('appA.png'),'app')
for n in 'A C D1 D2 D3 D4 D5'.split():
    f=f'fin/{n}.png' if os.path.exists(f'fin/{n}.png') else f'r_{n}.png'
    try: sv(Image.open(f),n)
    except Exception as e: print(n,e)
f='fin/B.png' if os.path.exists('fin/B.png') else 'r_B.png'
Image.open(f).save('web/a/B.png')
