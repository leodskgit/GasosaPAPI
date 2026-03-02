import streamlit as st
import requests

# Configuração da página
st.set_page_config(page_title="Calculadora Híbrida Real", page_icon="⛽")

# --- FUNÇÕES DE API (FIPE) ---
def get_fipe_marcas():
    url = "https://parallelum.com.br/fipe/api/v1/carros/marcas"
    response = requests.get(url)
    return response.json()

def get_fipe_modelos(marca_id):
    url = f"https://parallelum.com.br/fipe/api/v1/carros/marcas/{marca_id}/modelos"
    response = requests.get(url)
    return response.json()['modelos']

def get_fipe_anos(marca_id, modelo_id):
    url = f"https://parallelum.com.br/fipe/api/v1/carros/marcas/{marca_id}/modelos/{modelo_id}/anos"
    response = requests.get(url)
    return response.json()

# --- BANCO DE DADOS DE CONSUMO (Simulado para o cruzamento) ---
# Em um app final, você pode usar um arquivo .csv com a tabela do INMETRO completa
consumo_db = {
    "BYD SONG PLUS": {"gas": 14.9, "elet": 5.3},
    "GWM HAVAL H6": {"gas": 11.7, "elet": 5.0},
    "VOLVO XC60": {"gas": 11.1, "elet": 4.5},
    "DEFAULT": {"gas": 10.0, "elet": 4.0} # Caso o modelo não esteja mapeado
}

# --- INTERFACE ---
st.title("⚡ Calculadora Híbrida Inteligente")
st.caption("Dados de modelos integrados via API da Tabela Fipe")

# Seleção Dinâmica
marcas = get_fipe_marcas()
marca_nome = st.selectbox("1. Escolha a Marca", [m['nome'] for m in marcas])
marca_id = next(m['codigo'] for m in marcas if m['nome'] == marca_nome)

modelos = get_fipe_modelos(marca_id)
modelo_nome = st.selectbox("2. Escolha o Modelo", [mo['nome'] for mo in modelos])
modelo_id = next(mo['codigo'] for mo in modelos if mo['nome'] == modelo_nome)

anos = get_fipe_anos(marca_id, modelo_id)
ano_nome = st.selectbox("3. Escolha o Ano", [a['nome'] for a in anos])

st.divider()

# Inputs de Preço
col1, col2 = st.columns(2)
with col1:
    p_gas = st.number_input("Gasolina (R$/L)", value=5.85)
with col2:
    p_kwh = st.number_input("Energia (R$/kWh)", value=0.95)

# Lógica de Cruzamento (Fipe -> Consumo)
# Aqui buscamos se o nome do modelo contém palavras-chave do nosso banco de consumo
consumo = consumo_db.get("DEFAULT")
for chave in consumo_db:
    if chave in modelo_nome.upper():
        consumo = consumo_db[chave]
        break

# Cálculos
cpk_gas = p_gas / consumo['gas']
cpk_elet = p_kwh / consumo['elet']

# Exibição
if cpk_elet < cpk_gas:
    st.success(f"🏆 **ELÉTRICO É MELHOR** (R$ {cpk_elet:.2f}/km)")
    limite = (p_gas * consumo['elet']) / consumo['gas']
    st.write(f"Vantajoso enquanto a energia custar menos de **R$ {limite:.2f}/kWh**")
else:
    st.warning(f"🏆 **GASOLINA É MELHOR** (R$ {cpk_gas:.2f}/km)")
    limite = (p_kwh * consumo['gas']) / consumo['elet']
    st.write(f"Vantajoso enquanto a gasolina custar menos de **R$ {limite:.2f}/L**")
