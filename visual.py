from flask import Flask, render_template_string
import pandas as pd
import os
from datetime import datetime

app = Flask(__name__)


# Carrega todos os CSVs gerados
def carregar_dados():
    categorias = {}
    arquivos = {
        "60-100%": "natura_60_100.csv",
        "50-59%": "natura_50_59.csv",
        "40-49%": "natura_40_49.csv",
        "30-39%": "natura_30_39.csv",
        "Menos de 30%": "natura_Menos_de_30.csv"
    }

    for categoria, arquivo in arquivos.items():
        if os.path.exists(arquivo):
            df = pd.read_csv(arquivo)
            categorias[categoria] = df.to_dict('records')

    return categorias


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Natura Friday - Produtos em Promoção</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
        }

        h1 {
            text-align: center;
            color: white;
            margin-bottom: 10px;
            font-size: 2.5em;
        }

        .subtitle {
            text-align: center;
            color: rgba(255,255,255,0.9);
            margin-bottom: 30px;
            font-size: 1.1em;
        }

        .disclaimer {
            background-color: #fff3cd;
            border: 1px solid #ffc107;
            border-radius: 8px;
            padding: 15px;
            margin-bottom: 20px;
            font-size: 14px;
            color: #856404;
        }

        .disclaimer strong {
            display: block;
            margin-bottom: 8px;
        }

        .categoria-section {
            margin-bottom: 40px;
        }

        .categoria-title {
            background: white;
            padding: 15px 20px;
            border-radius: 8px 8px 0 0;
            font-size: 1.5em;
            font-weight: bold;
            color: #667eea;
            border-left: 5px solid #667eea;
        }

        .produtos-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
            gap: 20px;
            background: white;
            padding: 20px;
            border-radius: 0 0 8px 8px;
        }

        .produto-card-link {
            text-decoration: none;
            color: inherit;
            display: block;
            height: 100%;
        }

        .produto-card {
            background: #f8f9fa;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            transition: transform 0.3s, box-shadow 0.3s;
            display: flex;
            flex-direction: column;
            height: 100%;
            cursor: pointer;
        }

        .produto-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 16px rgba(0,0,0,0.2);
        }

        .produto-imagem {
            width: 100%;
            height: 200px;
            background: #e9ecef;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
        }

        .produto-imagem img {
            max-width: 100%;
            max-height: 100%;
            object-fit: contain;
        }

        .produto-info {
            padding: 15px;
            flex-grow: 1;
            display: flex;
            flex-direction: column;
        }

        .produto-nome {
            font-weight: 600;
            color: #333;
            margin-bottom: 10px;
            font-size: 0.95em;
            line-height: 1.4;
            flex-grow: 1;
        }

        .desconto-badge {
            display: inline-block;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 8px 12px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 1.1em;
            text-align: center;
            margin-bottom: 10px;
        }

        .preco-section {
            background: #f0f0f0;
            padding: 10px;
            border-radius: 5px;
            margin-bottom: 10px;
            font-size: 0.9em;
        }

        .preco-original {
            color: #999;
            text-decoration: line-through;
            margin-bottom: 5px;
        }

        .preco-desconto {
            color: #667eea;
            font-weight: bold;
            font-size: 1.2em;
            margin-bottom: 5px;
        }

        .economia {
            color: #28a745;
            font-weight: bold;
        }

        .produto-link {
            display: inline-block;
            background: #0066cc;
            color: white !important;
            padding: 10px 15px;
            border-radius: 5px;
            text-decoration: none;
            text-align: center;
            font-weight: 500;
            transition: background 0.3s;
            margin-top: auto;
            pointer-events: none;
        }

        .produto-link:hover {
            background: #0052a3;
        }

        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-bottom: 30px;
        }

        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }

        .stat-number {
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
        }

        .stat-label {
            color: #666;
            margin-top: 5px;
            font-size: 0.9em;
        }

        .ofertas-especiais {
            background: white;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 30px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        }

        .ofertas-title {
            font-size: 2em;
            font-weight: bold;
            color: #667eea;
            text-align: center;
            margin-bottom: 20px;
        }

        .ofertas-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
        }

        .oferta-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 12px;
            padding: 5px;
            box-shadow: 0 8px 16px rgba(102, 126, 234, 0.3);
        }

        .oferta-content {
            background: white;
            border-radius: 8px;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            height: 100%;
        }

        .oferta-badge {
            background: #ff6b6b;
            color: white;
            padding: 10px;
            text-align: center;
            font-weight: bold;
            font-size: 1.2em;
            letter-spacing: 1px;
        }

        .vazio {
            text-align: center;
            padding: 40px;
            color: #999;
            font-size: 1.1em;
        }

        /* Regras para impressão/PDF - mantém cores */
        @media print {
            @page {
                margin: 10mm;
            }

            * {
                -webkit-print-color-adjust: exact !important;
                print-color-adjust: exact !important;
                color-adjust: exact !important;
            }

            html, body {
                background: white !important;
                padding: 0 !important;
                margin: 0 !important;
                height: auto !important;
                min-height: auto !important;
            }

            .container {
                max-width: 100% !important;
                padding: 0 !important;
                margin: 0 !important;
            }

            h1, .subtitle {
                color: #667eea !important;
            }

            .produto-card, .categoria-section {
                page-break-inside: avoid;
                break-inside: avoid;
            }

            /* Remove cabeçalho e rodapé padrão do navegador */
            @page {
                margin: 10mm;
            }

            /* Esconde URLs */
            a {
                text-decoration: none !important;
            }

            a[href]:after {
                content: "" !important;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎁 Natura Friday</h1>
        <p class="subtitle">Produtos em Promoção</p>

        <div class="disclaimer">
            <strong>⚠️ Aviso Importante:</strong>
            Os produtos podem ter seus valores alterados pela fornecedora sem aviso prévio. Este é apenas um catálogo com achados de produtos e seus respectivos links. Preços, disponibilidade e quantidades são de responsabilidade da plataforma oficial da fornecedora.
            <div style="margin-top: 10px; font-size: 13px; color: #666;">
                📅 Catálogo gerado em: {{ data_hora_atual }}
            </div>
        </div>

        <div class="stats">
            <div class="stat-card">
                <div class="stat-number">{{ total_produtos }}</div>
                <div class="stat-label">Total de Produtos</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{{ num_categorias }}</div>
                <div class="stat-label">Categorias</div>
            </div>
        </div>

        {% if produtos_destaque %}
        <div class="ofertas-especiais">
            <div class="ofertas-title">⚡ OFERTAS ESPECIAIS ⚡</div>
            <div class="ofertas-grid">
                {% for produto in produtos_destaque %}
                <div class="oferta-card">
                    <div class="oferta-content">
                        <div class="oferta-badge">🔥 SUPER OFERTA 🔥</div>
                        <a href="{{ produto.link }}" target="_blank" class="produto-card-link">
                            <div class="produto-card" style="margin: 0; box-shadow: none;">
                                <div class="produto-imagem">
                                    {% if produto.foto %}
                                        <img src="{{ produto.foto }}" alt="{{ produto.nome }}" onerror="this.style.display='none'">
                                    {% endif %}
                                </div>
                                <div class="produto-info">
                                    <div class="produto-nome">{{ produto.nome }}</div>
                                    <div class="desconto-badge">{{ produto.desconto }}% OFF</div>
                                    <div class="preco-section">
                                        <div class="preco-original">{{ produto.preco_original }}</div>
                                        <div class="preco-desconto">{{ produto.preco_desconto }}</div>
                                        <div class="economia">Economiza: {{ produto.economia }}</div>
                                    </div>
                                    <span class="produto-link">Ver Produto</span>
                                </div>
                            </div>
                        </a>
                    </div>
                </div>
                {% endfor %}
            </div>
        </div>
        {% endif %}

        {% for categoria, produtos in categorias.items() %}
        <div class="categoria-section">
            <div class="categoria-title">
                {% if categoria == "60-100%" %}🔥{% elif categoria == "50-59%" %}⭐{% else %}💜{% endif %}
                {{ categoria }} - {{ produtos|length }} produtos
            </div>
            <div class="produtos-grid">
                {% if produtos %}
                    {% for produto in produtos %}
                    <a href="{{ produto.link }}" target="_blank" class="produto-card-link">
                        <div class="produto-card">
                            <div class="produto-imagem">
                                {% if produto.foto %}
                                    <img src="{{ produto.foto }}" alt="{{ produto.nome }}" onerror="this.style.display='none'">
                                {% endif %}
                            </div>
                            <div class="produto-info">
                                <div class="produto-nome">{{ produto.nome }}</div>
                                <div class="desconto-badge">{{ produto.desconto }}% OFF</div>
                                <div class="preco-section">
                                    <div class="preco-original">{{ produto.preco_original }}</div>
                                    <div class="preco-desconto">{{ produto.preco_desconto }}</div>
                                    <div class="economia">Economiza: {{ produto.economia }}</div>
                                </div>
                                <span class="produto-link">Ver Produto</span>
                            </div>
                        </div>
                    </a>
                    {% endfor %}
                {% else %}
                    <div class="vazio">Nenhum produto encontrado nesta categoria</div>
                {% endif %}
            </div>
        </div>
        {% endfor %}
    </div>
</body>
</html>
"""


@app.route('/')
def index():
    categorias = carregar_dados()
    total_produtos = sum(len(p) for p in categorias.values())

    # Pega a data e hora atual formatada
    data_hora_atual = datetime.now().strftime("%d/%m/%Y às %H:%M:%S")

    # Pega os 2 primeiros produtos para destaque
    produtos_destaque = []
    for produtos in categorias.values():
        produtos_destaque.extend(produtos[:2])
        if len(produtos_destaque) >= 2:
            produtos_destaque = produtos_destaque[:2]
            break

    return render_template_string(
        HTML_TEMPLATE,
        categorias=categorias,
        total_produtos=total_produtos,
        num_categorias=len(categorias),
        data_hora_atual=data_hora_atual,
        produtos_destaque=produtos_destaque
    )


if __name__ == '__main__':
    print("🚀 Servidor rodando em http://localhost:5000")
    app.run(debug=True, port=5000)