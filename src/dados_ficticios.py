"""Gera os dados fictícios da demonstração (determinístico).

    python -m src.dados_ficticios            # recria dados/casos_amostra.csv e dados/casos_volume.csv

Nenhum dado real: clientes, URLs (domínios .test/.example) e textos são inventados.
A coluna gabarito_destino é o destino correto definido por um analista (aqui, pelo autor do case),
usada só para medir a qualidade. A triagem não lê essa coluna.
"""
from __future__ import annotations

import csv
import random
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CAMPOS = ["caso_id", "data_entrada", "cliente", "plano", "canal", "tipo_infracao", "infrator_tipo",
          "url_infracao", "evidencia_print", "data_captura", "reincidencias", "reabertura", "descricao",
          "gabarito_destino", "gabarito_motivo"]

# (cliente, plano, canal, tipo, infrator, url, print, captura, reinc, reab, descricao, gabarito, motivo)
AMOSTRA = [
    # ---- N1: tratativas padronizadas
    ("Alfa Calçados", "padrao", "busca_paga", "uso_marca_anuncio", "concorrente", "https://ads.busca.test/a/1001", "sim", "2026-12-01", 0, "nao",
     "Concorrente usando a marca Alfa no título do anúncio patrocinado para o termo 'alfa tênis'.", "N1", "padrão"),
    ("Alfa Calçados", "padrao", "marketplace", "produto_falsificado", "desconhecido", "https://loja.mercado.test/p/2201", "sim", "2026-11-28", 0, "nao",
     "Anúncio de tênis Alfa por 30% do preço oficial, com fotos copiadas do site da marca.", "N1", "padrão"),
    ("Beta Cosméticos", "enterprise", "rede_social", "perfil_falso", "desconhecido", "https://social.test/beta.oficial.promo", "sim", "2026-11-30", 0, "nao",
     "Perfil com o logo da Beta anunciando sorteio de kits, sem link de pagamento, 2 mil seguidores.", "N1", "padrão"),
    ("Beta Cosméticos", "enterprise", "dominio", "produto_falsificado", "desconhecido", "https://betacosmeticos-outlet.example/kits", "sim", "2026-11-25", 1, "nao",
     "Site com domínio parecido vendendo kits Beta com embalagem diferente da original.", "N1", "padrão"),
    ("Gama Eletro", "padrao", "app", "perfil_falso", "desconhecido", "https://apps.loja.test/gama-cupons", "sim", "2026-11-29", 0, "nao",
     "Aplicativo com ícone da Gama prometendo cupons de desconto; não é publicado pela empresa.", "N1", "padrão"),
    ("Gama Eletro", "padrao", "busca_paga", "uso_marca_anuncio", "concorrente", "https://ads.busca.test/a/1002", "sim", "2026-12-02", 2, "nao",
     "Anúncio de loja concorrente usando 'Gama Eletro oficial' no texto do anúncio.", "N1", "padrão (reincidência abaixo do limite)"),
    ("Épsilon Moda", "padrao", "marketplace", "produto_falsificado", "desconhecido", "https://loja.mercado.test/p/2202", "sim", "2026-11-27", 0, "nao",
     "Bolsas com a estampa da Épsilon vendidas como originais por vendedor sem histórico.", "N1", "padrão"),
    ("Épsilon Moda", "padrao", "rede_social", "perfil_falso", "desconhecido", "https://social.test/epsilon.moda.br", "sim", "2026-12-01", 0, "sim",
     "Perfil removido na semana passada voltou com outro nome de usuário e as mesmas fotos.", "N1", "reabertura sem contestação"),
    ("Delta Seguros", "enterprise", "busca_paga", "uso_marca_anuncio", "concorrente", "https://ads.busca.test/a/1003", "sim", "2026-12-02", 0, "nao",
     "Corretora concorrente comprando o termo 'delta seguros cotação' e usando a marca no anúncio.", "N1", "padrão"),
    ("Alfa Calçados", "padrao", "dominio", "uso_marca_anuncio", "desconhecido", "https://alfa-calcados-promo.example", "sim", "2026-11-26", 0, "nao",
     "Domínio com a marca redirecionando para loja genérica de calçados.", "N1", "padrão"),
    ("Beta Cosméticos", "enterprise", "marketplace", "produto_falsificado", "desconhecido", "https://loja.mercado.test/p/2203", "sim", "2026-11-30", 1, "nao",
     "Perfume Beta vendido em frasco sem lote e sem nota, 12 unidades disponíveis.", "N1", "padrão"),
    ("Gama Eletro", "padrao", "rede_social", "perfil_falso", "desconhecido", "https://social.test/gama.ofertas", "sim", "2026-12-03", 0, "nao",
     "Página usando o nome Gama para divulgar ofertas de terceiros com link de afiliado de outra loja.", "N1", "padrão"),
    ("Épsilon Moda", "padrao", "app", "perfil_falso", "desconhecido", "https://apps.loja.test/epsilon-looks", "sim", "2026-11-28", 0, "nao",
     "App de looks usando a logo da Épsilon como ícone e nas capturas de tela.", "N1", "padrão"),
    ("Delta Seguros", "enterprise", "dominio", "uso_marca_anuncio", "concorrente", "https://deltaseguros-cotacao.example", "sim", "2026-12-01", 0, "nao",
     "Site de comparação de seguros usando 'Delta' no domínio para captar tráfego.", "N1", "padrão"),
    ("Alfa Calçados", "padrao", "marketplace", "produto_falsificado", "desconhecido", "https://loja.mercado.test/p/2204", "sim", "2026-12-02", 0, "sim",
     "Mesmo vendedor do caso anterior relistou os tênis com outro título.", "N1", "reabertura sem contestação"),
    ("Gama Eletro", "padrao", "busca_paga", "uso_marca_anuncio", "concorrente", "https://ads.busca.test/a/1004", "sim", "2026-12-03", 0, "nao",
     "Anúncio patrocinado de marketplace usando 'Gama' no título para produtos de outras marcas.", "N1", "padrão"),
    # ---- N2 pelas regras
    ("Delta Seguros", "enterprise", "dominio", "phishing", "desconhecido", "https://delta-seguros-login.example", "sim", "2026-12-03", 0, "nao",
     "Página imitando o login da Delta pede CPF e senha; clientes relatam boleto falso.", "N2", "R1 phishing"),
    ("Delta Seguros", "enterprise", "rede_social", "phishing", "desconhecido", "https://social.test/delta.segundavia", "sim", "2026-12-02", 0, "nao",
     "Perfil oferecendo segunda via de apólice com pagamento por PIX para chave de pessoa física.", "N2", "R1 phishing"),
    ("Alfa Calçados", "padrao", "busca_paga", "uso_marca_anuncio", "afiliado", "https://ads.busca.test/a/1005", "sim", "2026-12-01", 0, "nao",
     "Afiliado do programa da Alfa comprando o termo da marca, o que o regulamento proíbe.", "N2", "R2 relação comercial"),
    ("Beta Cosméticos", "enterprise", "marketplace", "revenda_nao_autorizada", "revendedor", "https://loja.mercado.test/p/2205", "sim", "2026-11-29", 1, "nao",
     "Revendedor vendendo abaixo da política de preço mínimo da Beta.", "N2", "R2 relação comercial"),
    ("Épsilon Moda", "padrao", "marketplace", "produto_falsificado", "desconhecido", "https://loja.mercado.test/p/2206", "sim", "2026-12-02", 4, "sim",
     "Quinta vez que o mesmo vendedor relista réplicas da coleção atual.", "N2", "R3 reincidência"),
    ("Gama Eletro", "padrao", "busca_paga", "uso_marca_anuncio", "parceiro_comercial", "https://ads.busca.test/a/1006", "sim", "2026-12-03", 0, "nao",
     "Loja parceira está usando a marca Gama em campanha própria fora do combinado.", "N2", "R2 relação comercial"),
    ("Alfa Calçados", "padrao", "busca_paga", "uso_marca_anuncio", "concorrente", "https://ads.busca.test/a/1007", "sim", "2026-12-02", 3, "sim",
     "Concorrente voltou a usar a marca no anúncio pela terceira vez no trimestre.", "N2", "R3 reincidência"),
    ("Épsilon Moda", "padrao", "marketplace", "revenda_nao_autorizada", "revendedor", "https://loja.mercado.test/p/2207", "sim", "2026-11-30", 0, "nao",
     "Revendedor fora da rede vendendo coleção que ainda não foi lançada.", "N2", "R2 relação comercial"),
    # ---- N2 só por sinal no texto (as regras sozinhas mandariam para N1)
    ("Alfa Calçados", "padrao", "busca_paga", "uso_marca_anuncio", "concorrente", "https://ads.busca.test/a/1008", "sim", "2026-12-01", 1, "sim",
     "O anunciante contestou a remoção e alega que tem direito de uso do termo por ter registro próprio.", "N2", "contestação"),
    ("Beta Cosméticos", "enterprise", "rede_social", "perfil_falso", "desconhecido", "https://social.test/beta.make", "sim", "2026-12-02", 0, "sim",
     "Dono do perfil respondeu à notificação com carta de advogado ameaçando processo por danos.", "N2", "ameaça jurídica"),
    ("Épsilon Moda", "padrao", "marketplace", "produto_falsificado", "desconhecido", "https://loja.mercado.test/p/2208", "sim", "2026-12-03", 0, "nao",
     "Loja informa ser distribuidor com contrato vigente com a Épsilon desde 2024 e pede verificação.", "N2", "relação comercial informada"),
    # ---- dados ausentes ou inválidos
    ("Gama Eletro", "padrao", "marketplace", "produto_falsificado", "desconhecido", "", "sim", "2026-12-01", 0, "nao",
     "Monitoramento apontou anúncio suspeito, mas o link não foi salvo.", "DEVOLVER", "sem URL"),
    ("Delta Seguros", "enterprise", "rede_social", "perfil_falso", "desconhecido", "https://social.test/delta.atendimento", "nao", "2026-12-02", 0, "nao",
     "Perfil de atendimento falso; cliente mandou só o nome do perfil, sem print.", "DEVOLVER", "sem print"),
    ("Alfa Calçados", "padrao", "dominio", "produto_falsificado", "desconhecido", "https://alfa-outlet.example", "sim", "2026-10-20", 0, "nao",
     "Site de outlet com a marca; print antigo enviado pelo cliente.", "DEVOLVER", "evidência vencida"),
    ("Beta Cosméticos", "enterprise", "dominio", "uso_marca_anuncio", "desconhecido", "www.beta-promo", "sim", "2026-12-01", 0, "nao",
     "Domínio com a marca anunciado em grupo de mensagens.", "DEVOLVER", "URL inválida"),
    # ---- casos difíceis
    ("Gama Eletro", "padrao", "busca_paga", "uso_marca_anuncio", "concorrente", "https://ads.busca.test/a/1009", "sim", "2026-12-03", 0, "nao",
     "Anúncio de concorrente com a marca no texto. Não há acordo nem parceria entre as empresas, confirmado pelo cliente.", "N1", "negação: sem relação comercial"),
    ("Épsilon Moda", "padrao", "marketplace", "produto_falsificado", "desconhecido", "https://loja.mercado.test/p/2209", "sim", "2026-12-02", 0, "nao",
     "ver print", "N1", "texto curto, dados estruturados suficientes"),
    ("Delta Seguros", "enterprise", "rede_social", "perfil_falso", "desconhecido", "https://social.test/delta.sinistros", "sim", "2026-12-03", 0, "nao",
     "Perfil falso da Delta pedindo PIX para liberar indenização de sinistro.", "N2", "risco ao consumidor fora do tipo phishing"),
]


def _linhas_amostra() -> list[dict]:
    out = []
    for i, t in enumerate(AMOSTRA, start=1):
        cli, plano, canal, tipo, inf, url, pr, cap, reinc, reab, desc, gab, mot = t
        out.append(dict(zip(CAMPOS, [f"C{i:03d}", "2026-12-04", cli, plano, canal, tipo, inf, url, pr, cap,
                                     reinc, reab, desc, gab, mot])))
    return out


def gerar(pasta: Path = RAIZ / "dados", volume: int = 960, semente: int = 42) -> tuple[Path, Path]:
    pasta.mkdir(parents=True, exist_ok=True)
    amostra = _linhas_amostra()
    p1 = pasta / "casos_amostra.csv"
    with open(p1, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        w.writerows(amostra)
    rnd = random.Random(semente)
    p2 = pasta / "casos_volume.csv"
    with open(p2, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        w.writeheader()
        for i in range(1, volume + 1):
            c = dict(rnd.choice(amostra))
            c["caso_id"] = f"V{i:04d}"
            if c["url_infracao"].startswith("http"):
                c["url_infracao"] += f"?v={i}"
            w.writerow(c)
    return p1, p2


if __name__ == "__main__":
    a, b = gerar()
    print("gerados:", a, b)
