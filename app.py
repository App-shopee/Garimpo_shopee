
import hashlib
import json
import time
import google.generativeai as genai
import requests
import streamlit as st

st.set_page_config(page_title="Garimpo Shopee IA", page_icon="🛍️", layout="centered")

st.title("🛍️ Garimpo & Prompts Shopee")
st.write("Busque produtos campeões e gere prompts prontos para o celular.")

with st.sidebar:
    st.header("🔑 Configurações")
    shopee_app_id = st.text_input("Shopee App ID", type="password")
    shopee_secret = st.text_input("Shopee Secret Key", type="password")
    gemini_key = st.text_input("Google Gemini API Key", type="password")
    st.info("Insira suas chaves para ativar a busca real e a IA.")

categoria = st.selectbox(
    "Escolha o nicho da sua vitrine:",
    ["Todos os Mais Vendidos", "Utilidades Domésticas", "Cozinha", "Beleza e Cuidados", "Moda Feminina"]
)

palavra_chave = st.text_input("Ou digite um produto específico (opcional):", placeholder="Ex: organizador, escova alisadora...")

def buscar_produtos_shopee(app_id, secret, keyword):
    url = "https://shopee.com.br"
    timestamp = int(time.time())
    
    query = """
    query {
        productOfferV2(keyword: "%s", sortType: 2, limit: 10) {
            nodes {
                productName
                priceMin
                commissionRate
                sales
                ratingStar
                offerLink
                imageUrl
            }
        }
    }
    """ % (keyword if keyword else "ofertas")
    
    payload = json.dumps({"query": query})
    factor = f"{app_id}{timestamp}{payload}{secret}"
    signature = hashlib.sha256(factor.encode('utf-8')).hexdigest()
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"SHA256 Credential={app_id}, Timestamp={timestamp}, Signature={signature}"
    }
    
    response = requests.post(url, headers=headers, data=payload)
    return response.json()

def gerar_prompt_ia(api_key, nome_produto, preco, nicho):
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-1.5-flash')
    
    prompt = f"""
    Crie um kit rápido de divulgação para o produto '{nome_produto}' (R$ {preco}) do nicho '{nicho}'.
    Entregue exatamente neste formato curto para ler no celular:
    1. ROTEIRO DE VOZ (15s, tom natural de dica):
    2. PROMPT PARA VÍDEO IA (em inglês, estilo UGC realista 9:16):
    3. LEGENDA + HASHTAGS:
    """
    resposta = model.generate_content(prompt)
    return resposta.text

if st.button("🔍 Buscar Produtos Campeões", use_container_width=True):
    termo_busca = palavra_chave if palavra_chave else ("" if categoria == "Todos os Mais Vendidos" else categoria)
    
    if not shopee_app_id or not shopee_secret:
        st.warning("⚠️ Modo Demonstração (Aguardando sua API da Shopee). Veja como vai funcionar:")
        produtos_demo = [
            {"productName": "Mini Processador Triturador Elétrico USB 250ml", "priceMin": "24.90", "commissionRate": "12%", "sales": 4520, "ratingStar": "4.9", "offerLink": "https://shope.ee"},
            {"productName": "Escova Secadora Alisadora 3 em 1 Bivolt", "priceMin": "69.90", "commissionRate": "10%", "sales": 3180, "ratingStar": "4.8", "offerLink": "https://shope.ee"},
            {"productName": "Kit 10 Potes Herméticos Organizadores Cozinha", "priceMin": "54.90", "commissionRate": "14%", "sales": 2890, "ratingStar": "4.9", "offerLink": "https://shope.ee"}
        ]
        
        for prod in produtos_demo:
            with st.container(border=True):
                st.subheader(prod["productName"])
                st.write(f"💰 **Preço:** R$ {prod['priceMin']} | 📈 **Comissão:** {prod['commissionRate']} | ⭐ **Nota:** {prod['ratingStar']} ({prod['sales']} vendas)")
                st.code(prod["offerLink"], language="text")
                if gemini_key:
                    with st.expander("✨ Gerar Roteiro e Prompt de Vídeo"):
                        st.write(gerar_prompt_ia(gemini_key, prod["productName"], prod["priceMin"], categoria))
                else:
                    st.caption("Adicione sua chave gratuita do Google Gemini no menu lateral para gerar os prompts aqui.")
    else:
        try:
            dados = buscar_produtos_shopee(shopee_app_id, shopee_secret, termo_busca)
            lista = dados["data"]["productOfferV2"]["nodes"]
            for prod in lista:
                with st.container(border=True):
                    st.subheader(prod["productName"])
                    st.write(f"💰 **Preço:** R$ {prod['priceMin']} | 📈 **Comissão:** {prod['commissionRate']} | ⭐ **Nota:** {prod['ratingStar']} ({prod['sales']} vendas)")
                    st.write("🔗 **Seu Link de Afiliado:**")
                    st.code(prod["offerLink"], language="text")
                    if gemini_key:
                        with st.expander("✨ Gerar Roteiro e Prompt de Vídeo"):
                            with st.spinner("Escrevendo roteiro e prompts..."):
                                st.write(gerar_prompt_ia(gemini_key, prod["productName"], prod["priceMin"], categoria))
        except Exception as e:
            st.error(f"Erro ao conectar com a API da Shopee. Verifique suas chaves. Detalhe: {e}")
