import streamlit as st
from exportacao import preparar, imagem, png, zip_png, pdf
from gerador import CORES, NUMEROS

st.set_page_config(page_title='Elementos personalizados',page_icon='🧪',layout='wide')
st.title('Elementos personalizados')
st.caption('Transforme nomes em cartões inspirados na tabela periódica.')
if 'itens' not in st.session_state:
    st.session_state.itens=preparar(['Felipe','Bruno','Laura','Gabrielle','Morgan','Nicolas'])
    st.session_state.rev=0
with st.sidebar:
    st.header('Configurações')
    nomes=st.text_area('Lista de nomes (um por linha)',value='Felipe\nBruno\nLaura\nGabrielle\nMorgan\nNicolas',height=220)
    if st.button('Gerar cartões',type='primary',use_container_width=True):
        lista=[n.strip() for n in nomes.splitlines() if n.strip()]
        if not lista: st.warning('Insira pelo menos um nome.')
        elif len(lista)>200: st.warning('Use até 200 nomes por vez.')
        else:
            st.session_state.itens=preparar(lista); st.session_state.rev+=1
    cm=st.slider('Lado do cartão (cm)',3.0,9.0,7.62,step=.01)
    estilo=st.selectbox('Fonte',['Clássica','Moderna'])
    papel=st.selectbox('Papel para PDF',['A4','Letter (US)'])
    colunas=st.slider('Colunas na prévia',2,5,3)
    st.caption('A resolução de exportação é 300 DPI.')
itens=st.session_state.itens
rev=st.session_state.rev
st.subheader(f'{len(itens)} cartões')
st.caption('Abra “Editar cartão” para ajustar nome, símbolo, número e cor. A prévia acompanha as mudanças.')
cols=st.columns(colunas)
for i,item in enumerate(itens):
    with cols[i%colunas]:
        with st.container(border=True):
            with st.expander(f'Editar cartão {i+1}'):
                item['nome']=st.text_input('Nome',item['nome'],key=f'n{rev}_{i}',max_chars=100)
                novo=st.text_input('Símbolo',item['simbolo'],key=f's{rev}_{i}',max_chars=5)
                if novo!=item['simbolo']:
                    item['simbolo']=novo
                    if novo in NUMEROS: st.session_state[f'a{rev}_{i}']=str(NUMEROS[novo])
                item['numero']=st.text_input('Número',item['numero'],key=f'a{rev}_{i}',max_chars=12)
                item['cor']=st.color_picker('Cor',item['cor'],key=f'c{rev}_{i}')
            im=imagem(item,cm,estilo)
            st.image(im,use_container_width=True)
            st.download_button('PNG individual',png(im),file_name=f'cartao_{i+1:03d}.png',mime='image/png',key=f'd{rev}_{i}',use_container_width=True)
st.divider()
st.subheader('Exportar todos os cartões')
if st.button('Preparar arquivos para download',type='primary'):
    imagens=[imagem(item,cm,estilo) for item in itens]
    c1,c2=st.columns(2)
    c1.download_button('Baixar todos os PNGs (ZIP)',zip_png(itens,imagens),'cartoes.zip','application/zip',use_container_width=True)
    c2.download_button('Baixar PDF para impressão',pdf(imagens,papel),'cartoes.pdf','application/pdf',use_container_width=True)
    st.info('Na impressão, selecione tamanho real (100%) para manter as medidas.')
