# Dados

De onde vêm os dados do Escola no Mapa, como baixar de novo e o que cuidar ao usar.

Os arquivos brutos ficam em `data/raw/`, **fora do Git** (são vários GB).
Para reproduzir o projeto, baixe cada fonte pelo link indicado e salve no caminho indicado.

## Resumo

| Fonte | Edição | Para quê | Chave da escola |
|---|---|---|---|
| ENEM (microdados) | 2025 | <!-- para que o app usa? --> | `CO_ESCOLA` |
| IDEB por escola | 2025 | qualidade das escolas públicas | `ID_ESCOLA` |
| Censo Escolar (microdados) | 2025 | <!-- ? --> | `CO_ENTIDADE` |
| Catálogo de Escolas | 2025 | <!-- ? --> | `Código INEP` |

Todas usam o mesmo **código INEP** (8 dígitos), com nomes de coluna diferentes.
O código INEP é o id único de cada escola do Brasil que identifica a escola nas diferentes tabelas como chave extrangeira.

---

## IDEB por escola

**O que é:** o Índice de Desenvolvimento da Educação Básica, calculado pelo INEP para cada escola
a cada dois anos. O app usa como indicador de qualidade das escolas **públicas**.

**Onde baixar:** https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/ideb/resultados
- Edição 2025, baixada em 2026-10-26.
- 3 arquivos: anos iniciais, anos finais e ensino médio (`divulgacao_<etapa>_escolas_2025.zip`).
- Salvar em `data/raw/IDEB/`. Cada zip traz um `md5_*.txt` para conferir se o download veio íntegro.

**Como é o arquivo:**
- Planilha `.xlsx` (também tem `.ods`), feita para leitura humana: 9 linhas de título antes do
  cabeçalho técnico e notas explicativas no rodapé.
- Uma linha por escola e uma coluna por ano (formato "largo"). O médio começa em 2017; os anos iniciais e finais, em 2005.
- Colunas principais: `ID_ESCOLA`, `NO_ESCOLA`, `REDE`, `CO_MUNICIPIO`, `VL_OBSERVADO_<ano>` (o IDEB).

**Como o IDEB é calculado:** IDEB = **N × P**
- **N** = nota média padronizada de português e matemática no SAEB, de 0 a 10 (`VL_NOTA_MEDIA_<ano>`)
- **P** = indicador de aprovação, média harmônica das taxas de aprovação, de 0 a 1 (`VL_INDICADOR_REND_<ano>`)
- Conferido: no ensino médio 2025, `round(N × P, 1)` é igual ao IDEB publicado em todas as 17.584 escolas.

**Armadilhas:**
- Vários valores **não são número**:

  | Valor | Significado |
  |---|---|
  | `-` | sem dado |
  | `ND` | poucos alunos no SAEB |
  | `ND*` | não divulgado por portaria |
  | `ND**` | a escola ou a secretaria pediu para não divulgar |
  | `ND***` | 20% ou mais do material extraviado |
  | número com `*` | média veio de avaliação estadual, não do SAEB |

- As notas de 2015 estão gravadas como **texto com vírgula** (`'260,08'`), e não como número.
- "Sem dado" **nunca** pode virar zero.

**Limitações para quem usa o app:**
- **Escola particular não tem IDEB.** No ensino médio do Rio, as 33 privadas aparecem sem nota.
- Muitas públicas também ficam sem IDEB (`ND`). No Rio, só 193 das 302 escolas de ensino médio têm IDEB 2025.

---

## ENEM (microdados)

**O que é:** Dados do Exame Nacional do Ensino Médio (ENEM) que ocorre anualmente em todo Brasil. Os dados estão por participante, anonimizados. Os resultados do ENEM podem ser usados como indicadores sobre a educação brasileira. Para o app, é a única nota pública que caracteriza tanto escolas públicas como privadas. Porém só avalia o ensino médio.

**Onde baixar:** https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/enem
- Edição 2025, baixada em 2026-10-22.
- Salvar em `data/raw/microdados_enem_2025`. Um zip com 4 pastas
- dados principais ficam no arquivo "data/raw/microdados_enem_2025/DADOS/RESULTADOS_2025.csv"

**Como é o arquivo:**
- Texto em `.csv` , muito grande que não consegue ser aberta com excel ou bloco de notas. Tamanho: 2,1 GB e 4,8 milhões de linhas. 
- usa o separador ; 
- Usa encoding  ISO-8859-1 (Latin-1). É necessário atenção pois se lido como UTF-8 quebram.
- Cada linha é um participante e as colunas são suas informações na prova.
- Colunas principais: `CO_ESCOLA`, `CO_MUNICIPIO_ESC`, `TP_DEPENDENCIA_ADM_ESC`, `TP_PRESENCA_CN/CH/LC/MT`, `NU_NOTA_CN`, NU_NOTA/CH/LC/MT, `NU_NOTA_REDACAO`, `TP_STATUS_REDACAO`.

**Armadilhas:**
-  Só 36% (1.739.028 de 4.810.772 linhas) das linhas têm escola. CO_ESCOLA é a "escola de conclusão do ensino médio": só quem concluiu em 2025 tem. Treineiros e quem já se formou ficam sem.
- RESULTADOS e PARTICIPANTES não se ligam. O id de um é NU_SEQUENCIAL e o do outro é NU_INSCRICAO. O INEP separou para não dar para reidentificar ninguém (LGPD). Por isso não dá para saber renda ou perfil dos alunos de cada escola.
- Ausente fica com nota vazia, e vazio não é zero. Em TP_PRESENCA_*, 0 = faltou, 1 = presente e 2 = eliminado. A média só pode usar quem estava presente. Existem zeros de verdade, mas são raros (893 presentes com 0 em matemática).
- Redação com problema vira 0 de verdade. Se TP_STATUS_REDACAO ≠ 1 (em branco, anulada, fuga ao tema, cópia...), a nota é 0, não vazio. É um zero legítimo, mas é bom saber que ele existe.
- Rede é código: TP_DEPENDENCIA_ADM_ESC 1 = federal, 2 = estadual, 3 = municipal, 4 = privada. No Rio não há nenhuma municipal, porque a prefeitura praticamente não oferece ensino médio.
-  Códigos que começam com 600 não existem no Censo. Ainda em investigação (143 códigos, 802 alunos).

**Limitações:**

- O peso da nota de poucos alunos que fizeram o ENEM para uma escola só pode não ser confiável. Possibilidade: limitar a pelo menos 10 alunos presentes na prova em uma escola. Se não atingir o limite não aparece o indicador do ENEM
- A nota do ENEM só avalia o ensino médio. Escolas que não tem ensino médio ficam sem o indicador.
- Só quem escolheu fazer a prova. O ENEM não é obrigatório. Uma escola onde só os melhores alunos fazem a prova tira média mais alta. Dá para calcular a taxa de participação cruzando com as matrículas do 3º ano no Censo, mas isso fica para depois.
- Esse indicador reflete a um grupo de alunos. 
<!--
Use o IDEB acima como modelo. Perguntas para guiar:

O que é: o que é o ENEM e para que o app usa? (dica: que etapa e quais redes ele cobre?)

Onde baixar: link, edição, data em que você baixou, qual arquivo da pasta DADOS é o que importa, onde salvar.

Como é o arquivo: separador? encoding? tamanho? uma linha é o quê (uma escola? um aluno?)
  Quais colunas você vai usar?

Armadilhas:
  - Por que RESULTADOS e PARTICIPANTES não se ligam? (LGPD)
  - Quem tem CO_ESCOLA preenchido? (nem todo inscrito tem escola)
  - O arquivo é grande demais para abrir de uma vez → o que o importador precisa fazer?
  - Os códigos que começam com 600 (não existem no Censo)

Limitações:
  - Por que a média de escola com poucos alunos engana? O que o app vai fazer com isso?
  - O ENEM é a única nota pública das particulares, mas só para qual etapa?
-->

---

## Censo Escolar (microdados)

<!--
Perguntas para guiar:

O que é: quem responde o Censo? Para que o app usa? (dica: infraestrutura, rede, situação)

Onde baixar: link, edição, data, qual das 6 tabelas importa, onde salvar. Tem md5?

Como é o arquivo: separador, encoding, número de colunas. Onde fica a explicação de cada coluna?
  (dica: dicionário de dados, nos Anexos)

Armadilhas:
  - Que campos foram retirados em 2025 e por quê? Para onde foram?
  - Códigos numéricos: TP_DEPENDENCIA 1, 2, 3, 4 = ? TP_SITUACAO_FUNCIONAMENTO = ?

Limitações:
  - O Censo é autodeclarado pela escola (o INEP audita por amostra:
    Pesquisa de Controle de Qualidade, edições 2011 e 2017).
-->

---

## Catálogo de Escolas

<!--
Perguntas para guiar:

O que é: para que o app usa? (dica: é a única fonte de ...)

Onde baixar: aqui NÃO tem link direto. Escreva o PASSO A PASSO que você fez no painel
  (onde clicou, que filtros usou, qual opção de exportação escolheu). Inclua a data.
  E o limite de 100.000 linhas: o que acontece e como contornar?

Como é o arquivo: é diferente dos outros do INEP (separador? encoding? BOM?)
  Como vem o endereço? (um campo só ou separado?)

Armadilhas:
  - Escolas sem latitude/longitude: quantas no Rio? De qual rede?
  - Escolas que estão no Catálogo mas não no Censo 2025.

Limitações / decisões:
  - Telefone: por que o app NÃO guarda.
  - Escolas sem coordenada: o que o app vai fazer (geocodificação pelo endereço/CEP, guardando a precisão).
-->

---

## Fontes que avaliei e não uso

<!--
Liste em 1 linha cada, com o motivo:
  - Evolucional (ranking ENEM) →
  - Guia do GLOBO →
  - Pesquisa de Controle de Qualidade do Censo →
  - Estimar mensalidade com dados públicos →
-->
