from io import BytesIO
from zipfile import ZipFile, ZIP_DEFLATED
import re
from PIL import Image, ImageDraw, ImageFont
from gerador import escolher_simbolo, NUMEROS, CORES, fonte

DPI = 300

def preparar(nomes):
    return [dict(nome=n, simbolo=(s:=escolher_simbolo(n)), numero=str(NUMEROS.get(s,'—')), cor=CORES[i%len(CORES)]) for i,n in enumerate(nomes)]

def imagem(item, cm=7.62, estilo='Clássica'):
    size=round(cm/2.54*DPI)
    im=Image.new('RGB',(size,size),item['cor']); d=ImageDraw.Draw(im)
    ink='#171717'; d.rectangle((2,2,size-3,size-3),outline=ink,width=max(2,round(size*.01)))
    def font(n):
        if estilo=='Moderna':
            for p in ('C:/Windows/Fonts/arial.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/System/Library/Fonts/Supplemental/Arial.ttf','DejaVuSans.ttf'):
                try: return ImageFont.truetype(p,n)
                except OSError: pass
        return fonte(n)
    def text(t,x,y,ratio,anchor):
        n=max(10,round(size*ratio)); f=font(n)
        while d.textlength(t,font=f)>size*.86 and n>5:
            n=max(5,n-3); f=font(n)
        d.text((x,y),t,font=f,fill=ink,anchor=anchor)
    text(str(item['numero']),size*.05,size*.04,.10,'lt')
    text(item['simbolo'],size/2,size*.49,.40,'mm')
    text(item['nome'],size/2,size*.85,.13,'mm')
    return im

def png(im):
    out=BytesIO(); im.save(out,format='PNG',dpi=(DPI,DPI)); return out.getvalue()

def zip_png(itens, imagens):
    out=BytesIO()
    with ZipFile(out,'w',ZIP_DEFLATED) as z:
        for i,(item,im) in enumerate(zip(itens,imagens),1):
            nome=re.sub(r'[^\w-]+','_',item['nome']).strip('_') or 'cartao'
            z.writestr(f'{i:03d}_{nome}.png',png(im))
    return out.getvalue()

def pdf(imagens, papel='A4'):
    w,h=(2480,3508) if papel=='A4' else (2550,3300)
    s=imagens[0].width; gap=60; margem=118
    cols=(w-2*margem+gap)//(s+gap); rows=(h-2*margem+gap)//(s+gap)
    if cols<1 or rows<1: raise ValueError('Cartão grande demais para a página.')
    total=cols*rows; pages=[]
    x=(w-(cols*s+(cols-1)*gap))//2; y=(h-(rows*s+(rows-1)*gap))//2
    for start in range(0,len(imagens),total):
        page=Image.new('RGB',(w,h),'white')
        for j,im in enumerate(imagens[start:start+total]): page.paste(im,(x+j%cols*(s+gap),y+j//cols*(s+gap)))
        pages.append(page)
    out=BytesIO(); pages[0].save(out,format='PDF',save_all=True,append_images=pages[1:],resolution=DPI); return out.getvalue()
