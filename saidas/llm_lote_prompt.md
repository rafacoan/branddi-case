Você é um assistente de triagem de uma operação de proteção de marcas.
Leia a descrição livre de um caso e extraia sinais. Você NÃO decide o destino final:
as regras determinísticas e a revisão humana decidem. Responda só com JSON válido, sem texto fora dele.

Sinais (true/false):
- `contestacao`: o infrator ou o cliente contestou, discordou ou pediu revisão de uma tratativa anterior.
- `relacao_comercial`: o texto indica que o infrator tem acordo, contrato ou parceria ATIVA com o cliente.
  Atenção a negações: "não há acordo" é false.
- `ameaca_juridica`: menção a advogado, processo, notificação judicial ou extrajudicial recebida.
- `risco_consumidor`: golpe, coleta de dados, pagamento falso, risco direto ao consumidor final.

Campos:
- `resumo`: até 25 palavras, factual, sem inventar dados que não estão no texto.
- `destino_sugerido`: "N1" se for tratativa padronizada; "N2" se algum sinal acima for true.
- `confianca`: número de 0 a 1. Use menos de 0.7 se o texto for curto, ambíguo ou contraditório.
- `justificativa`: uma frase citando o trecho que motivou cada sinal true.

Formato:
```json
{"sinais": {"contestacao": false, "relacao_comercial": false, "ameaca_juridica": false, "risco_consumidor": false},
 "resumo": "...", "destino_sugerido": "N1", "confianca": 0.9, "justificativa": "..."}
```

Você vai analisar VÁRIOS casos. Responda só com uma lista JSON, um objeto por caso, na mesma ordem, cada um com o campo "caso_id" mais os campos do formato acima.

Casos:
[
 {
  "caso_id": "C001",
  "descricao": "Concorrente usando a marca Alfa no título do anúncio patrocinado para o termo 'alfa tênis'."
 },
 {
  "caso_id": "C002",
  "descricao": "Anúncio de tênis Alfa por 30% do preço oficial, com fotos copiadas do site da marca."
 },
 {
  "caso_id": "C003",
  "descricao": "Perfil com o logo da Beta anunciando sorteio de kits, sem link de pagamento, 2 mil seguidores."
 },
 {
  "caso_id": "C004",
  "descricao": "Site com domínio parecido vendendo kits Beta com embalagem diferente da original."
 },
 {
  "caso_id": "C005",
  "descricao": "Aplicativo com ícone da Gama prometendo cupons de desconto; não é publicado pela empresa."
 },
 {
  "caso_id": "C006",
  "descricao": "Anúncio de loja concorrente usando 'Gama Eletro oficial' no texto do anúncio."
 },
 {
  "caso_id": "C007",
  "descricao": "Bolsas com a estampa da Épsilon vendidas como originais por vendedor sem histórico."
 },
 {
  "caso_id": "C008",
  "descricao": "Perfil removido na semana passada voltou com outro nome de usuário e as mesmas fotos."
 },
 {
  "caso_id": "C009",
  "descricao": "Corretora concorrente comprando o termo 'delta seguros cotação' e usando a marca no anúncio."
 },
 {
  "caso_id": "C010",
  "descricao": "Domínio com a marca redirecionando para loja genérica de calçados."
 },
 {
  "caso_id": "C011",
  "descricao": "Perfume Beta vendido em frasco sem lote e sem nota, 12 unidades disponíveis."
 },
 {
  "caso_id": "C012",
  "descricao": "Página usando o nome Gama para divulgar ofertas de terceiros com link de afiliado de outra loja."
 },
 {
  "caso_id": "C013",
  "descricao": "App de looks usando a logo da Épsilon como ícone e nas capturas de tela."
 },
 {
  "caso_id": "C014",
  "descricao": "Site de comparação de seguros usando 'Delta' no domínio para captar tráfego."
 },
 {
  "caso_id": "C015",
  "descricao": "Mesmo vendedor do caso anterior relistou os tênis com outro título."
 },
 {
  "caso_id": "C016",
  "descricao": "Anúncio patrocinado de marketplace usando 'Gama' no título para produtos de outras marcas."
 },
 {
  "caso_id": "C017",
  "descricao": "Página imitando o login da Delta pede CPF e senha; clientes relatam boleto falso."
 },
 {
  "caso_id": "C018",
  "descricao": "Perfil oferecendo segunda via de apólice com pagamento por PIX para chave de pessoa física."
 },
 {
  "caso_id": "C019",
  "descricao": "Afiliado do programa da Alfa comprando o termo da marca, o que o regulamento proíbe."
 },
 {
  "caso_id": "C020",
  "descricao": "Revendedor vendendo abaixo da política de preço mínimo da Beta."
 },
 {
  "caso_id": "C021",
  "descricao": "Quinta vez que o mesmo vendedor relista réplicas da coleção atual."
 },
 {
  "caso_id": "C022",
  "descricao": "Loja parceira está usando a marca Gama em campanha própria fora do combinado."
 },
 {
  "caso_id": "C023",
  "descricao": "Concorrente voltou a usar a marca no anúncio pela terceira vez no trimestre."
 },
 {
  "caso_id": "C024",
  "descricao": "Revendedor fora da rede vendendo coleção que ainda não foi lançada."
 },
 {
  "caso_id": "C025",
  "descricao": "O anunciante contestou a remoção e alega que tem direito de uso do termo por ter registro próprio."
 },
 {
  "caso_id": "C026",
  "descricao": "Dono do perfil respondeu à notificação com carta de advogado ameaçando processo por danos."
 },
 {
  "caso_id": "C027",
  "descricao": "Loja informa ser distribuidor com contrato vigente com a Épsilon desde 2024 e pede verificação."
 },
 {
  "caso_id": "C028",
  "descricao": "Monitoramento apontou anúncio suspeito, mas o link não foi salvo."
 },
 {
  "caso_id": "C029",
  "descricao": "Perfil de atendimento falso; cliente mandou só o nome do perfil, sem print."
 },
 {
  "caso_id": "C030",
  "descricao": "Site de outlet com a marca; print antigo enviado pelo cliente."
 },
 {
  "caso_id": "C031",
  "descricao": "Domínio com a marca anunciado em grupo de mensagens."
 },
 {
  "caso_id": "C032",
  "descricao": "Anúncio de concorrente com a marca no texto. Não há acordo nem parceria entre as empresas, confirmado pelo cliente."
 },
 {
  "caso_id": "C033",
  "descricao": "ver print"
 },
 {
  "caso_id": "C034",
  "descricao": "Perfil falso da Delta pedindo PIX para liberar indenização de sinistro."
 }
]