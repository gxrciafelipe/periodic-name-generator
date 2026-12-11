from __future__ import annotations

import csv
import re
import unicodedata
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
SIZE = 900
CORES = ['#F9CA45', '#EF5350', '#3899DB', '#83C953', '#D85A9D', '#FFA43A', '#A88ADC', '#53CFC7']
SIMBOLOS = 'H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og'.split()
NUMEROS = {s: i for i, s in enumerate(SIMBOLOS, 1)}

def normalizar(s: str) -> str:
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c)).lower()

def escolher_simbolo(nome: str) -> str:
    n = re.sub('[^a-z]', '', normalizar(nome))
    for tamanho in (2, 1):
        candidato = n[:tamanho].capitalize()
        if candidato in NUMEROS:
            return candidato
    for i in range(1, len(n)):
        for tamanho in (2, 1):
            candidato = n[i:i+tamanho].capitalize()
            if candidato in NUMEROS:
                return candidato
    return n[:2].capitalize() or '?'

def fonte(tamanho: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for caminho in ('C:/Windows/Fonts/times.ttf', '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf', '/usr/share/fonts/truetype/liberation2/LiberationSerif-Regular.ttf', '/System/Library/Fonts/Supplemental/Times New Roman.ttf', 'DejaVuSerif.ttf'):
        try:
            return ImageFont.truetype(caminho, tamanho)
        except OSError:
            pass
    return ImageFont.load_default(size=tamanho)

def texto_central(draw: ImageDraw.ImageDraw, texto: str, y: int, tamanho: int, largura: int = 780) -> None:
    f = fonte(tamanho)
    while draw.textlength(texto, font=f) > largura and tamanho > 12:
        tamanho -= 4
        f = fonte(tamanho)
    draw.text((SIZE/2,y), texto, font=f, fill='#171717', anchor='mm')

def cartao(nome: str, simbolo: str, numero: str | int, cor: str) -> Image.Image:
    img = Image.new('RGB', (SIZE,SIZE), cor)
    d = ImageDraw.Draw(img)
    d.rectangle((3,3,SIZE-4,SIZE-4), outline='#171717', width=9)
    d.text((45,35), str(numero), font=fonte(92), fill='#171717')
    texto_central(d, simbolo, 440, 365)
    texto_central(d, nome, 765, 117)
    return img

def main() -> None:
    pasta = BASE / 'cartoes'
    pasta.mkdir(exist_ok=True)
    imagens: list[Image.Image] = []
    arquivo = BASE / 'nomes.csv'
    if not arquivo.exists():
        print(f'Arquivo não encontrado: {arquivo}'); return
    with arquivo.open(encoding='utf-8-sig', newline='') as f:
        for linha in csv.DictReader(f):
            nome = (linha.get('nome') or '').strip()
            if not nome: continue
            i = len(imagens)
            simbolo = (linha.get('simbolo') or '').strip() or escolher_simbolo(nome)
            numero = (linha.get('numero') or '').strip() or str(NUMEROS.get(simbolo, '—'))
            cor = (linha.get('cor') or '').strip() or CORES[i % len(CORES)]
            img = cartao(nome, simbolo, numero, cor)
            seguro = re.sub(r'[^\w-]+','_',nome).strip('_')
            img.save(pasta/f'{i+1:03d}_{seguro}.png', dpi=(300,300))
            imagens.append(img)
    if not imagens:
        print('Adicione nomes ao arquivo nomes.csv.'); return
    # A4 a 300 dpi, 6 cartões de 7,62 cm por página.
    paginas: list[Image.Image] = []
    for inicio in range(0,len(imagens),6):
        pagina = Image.new('RGB',(2480,3508),'white')
        for j,img in enumerate(imagens[inicio:inicio+6]):
            pagina.paste(img,(310+(j%2)*960,344+(j//2)*960))
        paginas.append(pagina)
    paginas[0].save(BASE/'cartoes.pdf', save_all=True, append_images=paginas[1:], resolution=300)
    print(f'{len(imagens)} cartões gerados em {pasta}. PDF: {BASE / "cartoes.pdf"}')

if __name__ == '__main__':
    main()
