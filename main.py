from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time
import re
import pandas as pd
import os
import glob

# URL da promoção Natura Friday
URL = "https://www.natura.com.br/c/natura-friday"


def limpar_csvs_antigos():
    """
    Remove todos os arquivos CSV gerados anteriormente
    """
    padroes = [
        "natura_*.csv",
        "natura_produtos_esgotados.csv"
    ]

    arquivos_removidos = 0

    for padrao in padroes:
        arquivos = glob.glob(padrao)
        for arquivo in arquivos:
            try:
                os.remove(arquivo)
                print(f"🗑️  Removido: {arquivo}")
                arquivos_removidos += 1
            except Exception as e:
                print(f"❌ Erro ao remover {arquivo}: {e}")

    if arquivos_removidos > 0:
        print(f"✅ {arquivos_removidos} arquivo(s) CSV antigo(s) removido(s)\n")
    else:
        print("ℹ️  Nenhum arquivo CSV antigo encontrado\n")


# Limpa arquivos antigos antes de começar
print("🧹 Limpando arquivos CSV antigos...")
limpar_csvs_antigos()

# Configuração do navegador
print("🚀 Iniciando navegador em modo headless (segundo plano)...")
options = Options()
options.add_argument("--headless=new")  # Modo headless (sem janela)
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-gpu")  # Desabilita GPU (melhor para servidores)
options.add_argument("--window-size=1920,1080")
options.add_argument("--disable-blink-features=AutomationControlled")  # Evita detecção de bot
options.add_argument(
    "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

# Inicia o Chrome via webdriver_manager
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
print("✅ Navegador iniciado com sucesso!\n")
driver.get(URL)

# Espera carregar os produtos
time.sleep(5)


def clicar_carregar_mais():
    """
    Tenta encontrar e clicar no botão 'Carregar mais resultados'
    Retorna True se conseguiu clicar, False caso contrário
    """
    try:
        # Procura pelo botão usando o data-testid
        botao = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="product-list-load-more"]'))
        )

        # Verifica se o botão está desabilitado
        if botao.get_attribute("disabled"):
            print("⚠️  Botão 'Carregar mais' está desabilitado")
            return False

        # Rola até o botão ficar visível
        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", botao)
        time.sleep(1)

        # Verifica se o botão é clicável
        botao_clicavel = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="product-list-load-more"]'))
        )

        # Clica no botão
        botao_clicavel.click()
        print("✅ Clicou em 'Carregar mais resultados'")
        return True

    except Exception as e:
        print(f"❌ Não foi possível clicar no botão: {str(e)}")
        return False


print("🔄 Clicando em 'Carregar mais resultados' até o final...\n")

# Clica no botão "Carregar mais resultados" até não haver mais
tentativas_sem_novos = 0
max_tentativas = 3

while tentativas_sem_novos < max_tentativas:
    # Conta quantos produtos tinha antes de clicar
    cards_antes = len(driver.find_elements(By.CSS_SELECTOR, '[id^="product-card"]'))

    # Tenta clicar no botão
    clicou = clicar_carregar_mais()

    if not clicou:
        print("⛔ Não há mais botão 'Carregar mais' disponível")
        tentativas_sem_novos += 1
        print(f"   Tentativas restantes: {max_tentativas - tentativas_sem_novos}")

        # Se não conseguiu clicar, verifica se realmente não tem mais botão
        if tentativas_sem_novos >= max_tentativas:
            print("⏹️  Finalizando busca - limite de tentativas atingido")
            break

        time.sleep(2)
        continue

    # Aguarda novos produtos carregarem
    time.sleep(3)

    # Conta quantos produtos tem agora
    cards_depois = len(driver.find_elements(By.CSS_SELECTOR, '[id^="product-card"]'))

    if cards_depois > cards_antes:
        print(f"   📈 {cards_antes} → {cards_depois} produtos carregados")
        tentativas_sem_novos = 0  # Reseta contador
    else:
        print(f"   ⚠️  Nenhum novo produto carregou ({cards_depois} produtos)")
        tentativas_sem_novos += 1
        print(f"   Tentativas restantes: {max_tentativas - tentativas_sem_novos}")

        # Se não carregou novos produtos após várias tentativas, finaliza
        if tentativas_sem_novos >= max_tentativas:
            print("⏹️  Finalizando busca - sem novos produtos")
            break

print("\n✅ Chegou ao final! Todos os produtos foram carregados.")

# Coleta final
print("\n📦 Coletando dados finais...")
html = driver.page_source
driver.quit()

# Processa o HTML
soup = BeautifulSoup(html, "lxml")
produtos = []
produtos_esgotados = []

cards = soup.select('[id^="product-card"]')
print(f"🔍 Total de cards encontrados: {len(cards)}\n")

for card in cards:
    try:
        # Verifica se o produto está esgotado
        esgotado_elemento = card.find("h4", string=re.compile(r"produto esgotado", re.IGNORECASE))
        is_esgotado = esgotado_elemento is not None

        # Extrai link do produto
        link_element = card.find("a", href=True)
        link = link_element["href"] if link_element else ""

        if not link:
            continue

        # Garante URL completa
        if link.startswith("/"):
            link = "https://www.natura.com.br" + link

        # Adiciona parâmetro de consultora
        if "?" in link:
            link += "&consultoria=iraneidegoes"
        else:
            link += "?consultoria=iraneidegoes"

        # Extrai nome do produto da URL
        # Formato: https://www.natura.com.br/p/NOME-DO-PRODUTO/...
        match = re.search(r'/p/([^/]+)', link)
        nome = match.group(1).replace("-", " ").title() if match else "Sem nome"

        # Extrai desconto
        desconto = card.select_one('#product-price-desconto span[aria-hidden="true"]')
        desconto_texto = desconto.get_text(strip=True) if desconto else ""
        desconto_num = int(re.sub(r"[^\d]", "", desconto_texto)) if desconto_texto else 0

        # Extrai preço original (com riscado)
        preco_original_elem = card.select_one('#product-price-de')
        preco_original_texto = preco_original_elem.get_text(strip=True) if preco_original_elem else ""
        preco_original_num = float(
            re.sub(r"[^\d,]", "", preco_original_texto).replace(",", ".")) if preco_original_texto else 0

        # Extrai preço com desconto
        preco_desconto_elem = card.select_one('#product-price-por')
        preco_desconto_texto = preco_desconto_elem.get_text(strip=True) if preco_desconto_elem else ""
        preco_desconto_num = float(
            re.sub(r"[^\d,]", "", preco_desconto_texto).replace(",", ".")) if preco_desconto_texto else 0

        # Calcula a diferença
        diferenca = preco_original_num - preco_desconto_num if preco_original_num > 0 else 0

        # Extrai imagem do produto
        img = card.find("img", {"alt": True})
        foto_url = img["src"] if img and "src" in img.attrs else ""

        produto_info = {
            "nome": nome,
            "desconto": desconto_num,
            "link": link,
            "foto": foto_url,
            "preco_original": f"R$ {preco_original_num:.2f}",
            "preco_desconto": f"R$ {preco_desconto_num:.2f}",
            "economia": f"R$ {diferenca:.2f}",
        }

        # Separa produtos esgotados dos disponíveis
        if is_esgotado:
            produtos_esgotados.append(produto_info)
            print(f"🚫 Produto esgotado: {nome}")
        elif desconto_num > 0:
            produtos.append(produto_info)

    except Exception as e:
        print(f"Erro ao processar card: {e}")
        continue

# Ordena por desconto
produtos.sort(key=lambda x: x["desconto"], reverse=True)

# Remove duplicatas dos produtos disponíveis
produtos_unicos = []
links_vistos = set()
for p in produtos:
    if p["link"] not in links_vistos:
        produtos_unicos.append(p)
        links_vistos.add(p["link"])

produtos = produtos_unicos

# Remove duplicatas dos produtos esgotados
esgotados_unicos = []
links_esgotados_vistos = set()
for p in produtos_esgotados:
    if p["link"] not in links_esgotados_vistos:
        esgotados_unicos.append(p)
        links_esgotados_vistos.add(p["link"])

produtos_esgotados = esgotados_unicos

# Categoriza por faixa de desconto (apenas produtos disponíveis)
categorias = {
    "60-100%": [p for p in produtos if p["desconto"] >= 60],
    "50-59%": [p for p in produtos if 50 <= p["desconto"] < 60],
    "40-49%": [p for p in produtos if 40 <= p["desconto"] < 50],
    "30-39%": [p for p in produtos if 30 <= p["desconto"] < 40],
    "Menos de 30%": [p for p in produtos if p["desconto"] < 30],
}

# Salva CSV separado para cada categoria (apenas disponíveis)
for categoria, itens in categorias.items():
    if itens:
        df = pd.DataFrame(itens)
        nome_arquivo = f"natura_{categoria.replace('-', '_').replace('%', '')}.csv"
        df.to_csv(nome_arquivo, index=False, encoding="utf-8-sig")
        print(f"✅ {categoria}: {len(itens)} produtos")
        print(f"   Arquivo: {nome_arquivo}\n")

# Salva produtos esgotados em arquivo separado
if produtos_esgotados:
    df_esgotados = pd.DataFrame(produtos_esgotados)
    df_esgotados.to_csv("natura_produtos_esgotados.csv", index=False, encoding="utf-8-sig")
    print(f"🚫 Produtos esgotados: {len(produtos_esgotados)} produtos")
    print(f"   Arquivo: natura_produtos_esgotados.csv\n")

# Resumo geral
print(f"📊 TOTAL DISPONÍVEL: {len(produtos)} produtos encontrados!")
print(f"Total com 60%+: {len(categorias['60-100%'])}")
print(f"Total com 50-59%: {len(categorias['50-59%'])}")
print(f"Total com 40-49%: {len(categorias['40-49%'])}")
print(f"Total com 30-39%: {len(categorias['30-39%'])}")
print(f"\n🚫 TOTAL ESGOTADO: {len(produtos_esgotados)} produtos")