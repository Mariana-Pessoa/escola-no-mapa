# Dados

De onde vêm os dados do Escola no Mapa, como baixar de novo e o que cuidar ao usar.

Os arquivos brutos ficam em `data/raw/`, **fora do Git** (são vários GB).
Para reproduzir o projeto, baixe cada fonte pelo link indicado e salve no caminho indicado.

## Resumo

| Fonte | Edição | Para quê | Chave da escola |
|---|---|---|---|
| ENEM (microdados) | 2025 | desempenho no ensino médio, públicas e privadas (match, só escolas com 10 alunos ou mais) | `CO_ESCOLA` |
| IDEB por escola | 2025 | qualidade das escolas públicas (ao lado, privada não tem) | `ID_ESCOLA` |
| Censo Escolar (microdados) | 2025 | lista das escolas em atividade, infraestrutura (match) e tempo integral (filtro) | `CO_ENTIDADE` |
| Catálogo de Escolas | 2025 | endereço e latitude/longitude, para pôr a escola no mapa | `Código INEP` |
| Indicadores educacionais (AFD, ATU, HAD, IRD, TDI, taxas de rendimento) | 2025 | alunos por turma, horas na escola e formação dos professores (match); atraso escolar e rendimento (ao lado) | `CO_ENTIDADE` |
| INSE | 2023 | em dúvida; se entrar, contexto do IDEB nas públicas | `ID_ESCOLA` |

Todas usam o mesmo **código INEP** (8 dígitos), com nomes de coluna diferentes.
O código INEP é o id único de cada escola do Brasil que identifica a escola nas diferentes tabelas como chave estrangeira.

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
- Códigos que começam com `600` não existem no Censo. São uma **máscara**: o INEP troca o código real quando a escola tem menos de 10 participantes, para proteger os alunos. No Rio são 143 códigos (802 alunos). Devem ser descartados, porque não dá para saber qual é a escola.

**Limitações:**

- O peso da nota de poucos alunos que fizeram o ENEM para uma escola só pode não ser confiável. Possibilidade: limitar a pelo menos 10 alunos presentes na prova em uma escola. Se não atingir o limite não aparece o indicador do ENEM
- A nota do ENEM só avalia o ensino médio. Escolas que não tem ensino médio ficam sem o indicador.
- Só quem escolheu fazer a prova. O ENEM não é obrigatório. Uma escola onde só os melhores alunos fazem a prova tira média mais alta. Dá para calcular a taxa de participação cruzando com as matrículas do 3º ano no Censo, mas isso fica para depois.
- Esse indicador reflete a um grupo de alunos. 
- O INEP **não recomenda** usar esses resultados para gerar rankings de escolas (está no leia-me dos microdados) e não calcula o ENEM por escola desde 2015. A média por escola deste projeto é um cálculo próprio, e não um dado oficial.


---

## Censo Escolar (microdados)


**O que é:** Pesquisa anual do INEP, respondida pelas próprias escolas, públicas e privadas, com dados declaratórios. É realizada em duas etapas. A primeira coleta informações sobre estabelecimentos de ensino, gestores, turmas, estudantes e profissionais escolares em sala de aula. A segunda reúne informações sobre movimento e rendimento escolar ao final do ano letivo. Para o app, traz informações das duas redes (pública e privada). O app usa o Censo para a infraestrutura da escola (entra no match), o tempo integral (filtro) e a situação de funcionamento (só mostrar escolas em atividade).

**Onde baixar:** https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/censo-escolar
- Edição 2025, baixada em 2026-10-26.
- Salvar em `data/raw/microdados_censo_escolar_2025/`. O zip traz 6 tabelas na pasta `dados/`.
- O app usa 2 delas: `dados/Tabela_Escola_2025_V2.csv` (infraestrutura e situação) e `dados/Tabela_Matricula_2025_V2.csv` (tempo integral).
- Tem md5 em `dados/md5_microdados_ed_basica_2025.txt` (conferido nas 6 tabelas).

**Como é o arquivo:**
- Texto em `.csv`, com separador `;` e encoding ISO-8859-1 (Latin-1), igual ao ENEM. Lido como UTF-8, os acentos quebram.
- Tabela de Escola: uma linha por escola do Brasil inteiro (cerca de 214 mil linhas), 290 colunas, 135 MB.
- Tabela de Matrícula: também uma linha por escola, com o número de matrículas por etapa (263 colunas). O tempo integral está nas colunas `QT_MAT_<etapa>_INT`, por exemplo `QT_MAT_FUND_AI_INT`.
- A chave da escola é `CO_ENTIDADE`.
- A explicação de cada coluna está no dicionário de dados, em `Anexos/ANEXO I - Dicionário de Dados/`, com uma aba por tabela.

**Armadilhas:**
- Rede e situação vêm como código:
  - `TP_DEPENDENCIA`: 1 = federal, 2 = estadual, 3 = municipal, 4 = privada.
  - `TP_SITUACAO_FUNCIONAMENTO`: 1 = em atividade, 2 = paralisada, 3 = extinta no ano do Censo, 4 = extinta em anos anteriores.
- O arquivo traz escolas fechadas. No Rio são 4.057 escolas, mas só 3.897 em atividade. É preciso filtrar `TP_SITUACAO_FUNCIONAMENTO = 1`.
- Desde 2025, não tem endereço, CEP nem latitude/longitude. O dicionário de dados diz que esses campos foram retirados e "permanecem disponíveis para consulta pública no Catálogo de Escolas", mas não explica por quê.
- O telefone também saiu, e esse por LGPD: o dicionário diz que havia registros com telefones pessoais.
- O arquivo md5 lista os nomes com `_v2` minúsculo, mas os arquivos se chamam `_V2`. Um script que compare os nomes exatos vai falhar.

**Limitações:**
- O Censo é autodeclarado pela escola (o INEP audita por amostra: Pesquisa de Controle de Qualidade, edições 2011 e 2017).
- O censo mede insumos, matrículas, infraestrutura e fluxo, mas não avalia diretamente aprendizagem nem qualidade de ensino
- O Censo diz só se o espaço existe e é usado. Não diz o tamanho nem o estado de conservação: uma "biblioteca" pode ser uma estante.

**Infraestrutura que entra no match:**

A lista completa, com a cobertura de cada item no Rio, está em `data/infraestrutura-censo-2025.txt` (gerada por `scripts/infraestrutura_censo.py`). Da Tabela de Escola, ficaram os itens que importam para a família, que variam entre escolas e que dá para explicar em uma frase. A 1ª versão do app foca no ensino fundamental e médio, por isso ficaram de fora itens só da educação infantil (parque infantil, banheiro infantil). Os % são das escolas do Rio em atividade, entre as que responderam.

| Item no app | Coluna(s) | Como explicar para a família | Pública | Privada |
|---|---|---|---|---|
| Faz algum tratamento do lixo | `IN_TRATAMENTO_LIXO_INEXISTENTE` = 0 | separa, reaproveita ou recicla o lixo | 18% | 54% |
| Banheiro acessível | `IN_BANHEIRO_PNE` | banheiro adaptado para pessoas com deficiência ou mobilidade reduzida | 64% | 55% |
| Elevador | `IN_ACESSIBILIDADE_ELEVADOR` | | 15% | 12% |
| Rampas | `IN_ACESSIBILIDADE_RAMPAS` | | 47% | 52% |
| Sala de atendimento especializado | `IN_SALA_ATENDIMENTO_ESPECIAL` | sala de recursos para o atendimento de alunos com deficiência (AEE) | 44% | 22% |
| Todas as salas climatizadas | `QT_SALAS_UTILIZA_CLIMATIZADAS` ≥ `QT_SALAS_UTILIZADAS` | todas as salas de aula têm ar-condicionado ou climatização | 86% | 73% |
| Alunos usam computador ou tablet | `IN_DESKTOP_ALUNO`, `IN_COMP_PORTATIL_ALUNO` ou `IN_TABLET_ALUNO` | a escola tem computador, notebook ou tablet para os alunos | 95% | 87% |
| Lousa digital | `IN_EQUIP_LOUSA_DIGITAL` | quadro interativo, ligado a computador | 12% | 12% |
| Biblioteca ou sala de leitura | `IN_BIBLIOTECA_SALA_LEITURA` | | 84% | 72% |
| Laboratório de ciências | `IN_LABORATORIO_CIENCIAS` | | 18% | 20% |
| Laboratório de informática | `IN_LABORATORIO_INFORMATICA` | | 44% | 31% |
| Auditório | `IN_AUDITORIO` | | 39% | 21% |
| Refeitório | `IN_REFEITORIO` | | 96% | 77% |
| Quadra coberta | `IN_QUADRA_ESPORTES_COBERTA` | quadra de esportes com cobertura | 45% | 43% |
| Piscina | `IN_PISCINA` | | 2% | 10% |
| Área verde | `IN_AREA_VERDE` | área com vegetação ou gramado | 42% | 28% |
| Horta | `IN_AREA_PLANTIO` | área de horta ou plantio | 26% | 10% |
| Sala de artes | `IN_SALA_ATELIE_ARTES` | | 15% | 13% |
| Sala de música | `IN_SALA_MUSICA_CORAL` | sala de música ou coral | 5% | 10% |
| Sala de dança | `IN_SALA_ESTUDIO_DANCA` | | 4% | 10% |
| Psicólogo | `QT_PROF_PSICOLOGO` > 0 | psicólogo escolar | 1% | 23% |
| Bibliotecário | `QT_PROF_BIBLIOTECARIO` > 0 | bibliotecário ou auxiliar de biblioteca | 31% | 21% |
| Coordenador de turno ou disciplina | `QT_PROF_COORDENADOR` > 0 | | 33% | 64% |
| Monitores de laboratório e tecnologia | `QT_PROF_MONITORES` > 0 | técnicos ou monitores de laboratório e de tecnologia educacional | 6% | 20% |
| Equipe de primeiros socorros | `QT_PROF_SAUDE` > 0 | bombeiro brigadista, enfermeiro, técnico de enfermagem ou socorrista | 1% | 11% |
| Segurança | `QT_PROF_SEGURANCA` > 0 | segurança, guarda ou vigia patrimonial | 5% | 10% |

<!--
Descrição vazia = o nome já se explica.
Profissionais: "tem pelo menos 1" na 1ª versão (são quantidades; 88888 = valor extremo, desconsiderar).
Lixo: nenhuma escola do Brasil marcou "não faz tratamento" junto com outra opção, e 251 não informaram (9).
-->

---

## Catálogo de Escolas

**O que é:** Reúne endereço, telefone e informações gerais da oferta educacional das escolas brasileiras de educação básica. Para o app é importante porque, desde 2025, é a única fonte de endereço e de latitude/longitude das escolas (o Censo deixou de trazer esses campos). É o que permite colocar as escolas no mapa.

**Onde baixar:** https://anonymousdata.inep.gov.br/analytics/saw.dll?Portal
A página tem interface para consultar os dados e também para exportar. Não tem link direto para o arquivo.
- Baixada em 2026-10-26.
- Salvar em `data/raw/catalogo-de-escolas/`.
- O app usa `Tabela da lista das escolas RJ - Detalhado.csv` (13.029 escolas do estado do RJ).
- A exportação para em **100.000 linhas** sem avisar. O `Tabela da lista das escolas TODAS.csv` tem exatamente 100.000 linhas: segue a ordem do código INEP (RO, AC, AM... BA) e para no meio de MG, então o RJ nem aparece. Para contornar, filtrar por UF antes de exportar.


**Como é o arquivo:**
- Diferente dos outros arquivos do INEP: separador `,` (e não `;`) e encoding **UTF-8 com BOM** (e não Latin-1). Para ler em Python, usar `encoding="utf-8-sig"`, senão o nome da 1ª coluna vem com o BOM grudado.
- Uma linha por escola, 19 colunas. A chave é `Código INEP`.
- O endereço vem num campo só, com o CEP no meio: `PRAIA DO ZUMBI, 25 ZUMBI. 21930-155 Rio de Janeiro - RJ.`. No Rio, 85 escolas têm o número "0" (provavelmente "sem número").
- Latitude e longitude em colunas separadas, com ponto decimal (`-22.92253821`).
- A situação vem em texto na coluna `Restrição de Atendimento` (por exemplo, `ESCOLA EM FUNCIONAMENTO E SEM RESTRIÇÃO DE ATENDIMENTO`, `ESCOLA PARALISADA`).

**Armadilhas:**
- No Rio são 4.153 escolas no Catálogo, e **925 não têm latitude/longitude**: 799 privadas, 66 municipais, 55 estaduais e 5 federais. Dessas, 733 estão em atividade no Censo 2025. Todas as 925 têm CEP no endereço.
- As coordenadas que existem caem todas dentro do município do Rio.
- O Catálogo e o Censo 2025 não têm as mesmas escolas:
  - 265 escolas estão no Catálogo e não estão no Censo 2025. Todas são privadas, e 213 aparecem no Catálogo como "em funcionamento".
  - 136 escolas em atividade no Censo 2025 não estão no Catálogo: 134 privadas, 1 estadual e 1 municipal.
  - Suspeita (não confirmada): o Catálogo exportado em 26/10 ainda não estava na mesma edição do Censo. Conferir no painel o ano de referência.

**Limitações:**
- Limites de exportação e análise em lote.
- Atualização anual (defasagem no dia a dia).

**Decisões:**
- A lista de escolas do app vem do Censo (só as em atividade). Do Catálogo entram o endereço e a coordenada, cruzando pelo código INEP. As 265 que só estão no Catálogo ficam de fora, e as 136 que só estão no Censo ficam sem endereço até a próxima edição do Catálogo.
- Escolas sem coordenada: geocodificar pelo endereço ou CEP, guardando a precisão (endereço exato ou só CEP).
- Telefone: o app não guarda. O próprio Censo tirou o telefone por LGPD, porque havia telefones pessoais entre os registros.

---

## Indicadores educacionais por escola



O que é: Indicadores calculados a partir do Censo Escolar pelo próprio Inep. Úteis pois já usam uma metodologia pré estabelecida e confiável. Dados das redes Pública e Privada.

Onde baixar: 
  Cada indicador vem em 3 níveis (escolas, municípios e Brasil/UF). O app usa só o de escolas. Cada pasta traz um MD5_*.txt para conferir o download.

  AFD: 
    **Onde baixar:** https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/indicadores-educacionais/adequacao-da-formacao-docente
  - Edição 2025, baixada em 2026-12-09.
  - dados principais ficam no arquivo "data/raw/AFD/AFD_2025_ESCOLAS/AFD_ESCOLAS_2025.xlsx"

  ATU: 
    **Onde baixar:** https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/indicadores-educacionais/media-de-alunos-por-turma
  - Edição 2025, baixada em 2026-12-09.
  - dados principais ficam no arquivo "data/raw/ATU/ATU_2025_ESCOLAS/ATU_ESCOLAS_2025.xlsx"

  HAD: 
      **Onde baixar:** https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/indicadores-educacionais/media-de-horas-aula-diaria
    - Edição 2025, baixada em 2026-12-10.
    - dados principais ficam no arquivo "data/raw/HAD/HAD_2025_ESCOLAS/HAD_ESCOLAS_2025.xlsx"

  IRD: 
    **Onde baixar:** https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/indicadores-educacionais/regularidade-do-corpo-docente
  - Edição 2025, baixada em 2026-12-10.
  - dados principais ficam no arquivo "data/raw/IRD/IRD_2025_ESCOLAS/IRD_ESCOLAS_2025.xlsx"

  TDI: 
    **Onde baixar:** https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/indicadores-educacionais/taxas-de-distorcao-idade-serie
  - Edição 2025, baixada em 2026-12-09.
  - dados principais ficam no arquivo "data/raw/TDI/TDI_2025_ESCOLAS/TDI_ESCOLAS_2025.xlsx"

  Taxas de rendimento: 
    **Onde baixar:** https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/indicadores-educacionais/taxas-de-rendimento-escolar
  - Edição 2025, baixada em 2026-11-24.
  - dados principais ficam no arquivo "data/raw/tx_rend/tx_rend_escolas_2025/tx_rend_escolas_2025.xlsx"

| Sigla | Indicador | O que mede | Etapas | Pasta em `data/raw/` |
|---|---|---|---|---|
| AFD | Adequação da formação docente | % de docências (professor × disciplina × turma) em cada um de 5 grupos, conforme a formação acadêmica é adequada à disciplina que lecionam | infantil, fundamental, médio e EJA | `AFD/` |
| ATU | Média de alunos por turma | Média oficial de alunos por turma calculada pelo Inep |  infantil, fundamental e médio (também por série) | `ATU/` |
| HAD | Horas-aula diárias | quantas horas por dia, em média, o aluno passa na escola ou em atividades escolares (aulas, atividades complementares, itinerários do médio e AEE); ajuda a identificar tempo integral |  infantil, fundamental e médio (também por série)| `HAD/` |
| IRD | Regularidade do docente | o quanto os professores permanecem na mesma escola, olhando os últimos 5 anos (2021 a 2025); nota de 0 (muita troca) a 5 (equipe estável) | uma nota só para a escola toda, sem separar por etapa | `IRD/` |
| TDI | Distorção idade-série | % de alunos com 2 anos ou mais de atraso em relação à idade esperada para a série | fundamental e médio (também por série) | `TDI/` |
| — | Taxas de rendimento | % de alunos aprovados, reprovados e que abandonaram a escola no ano | fundamental e médio (também por série) | `tx_rend/` |


**Como é o arquivo:**
- Planilha `.xlsx` (também tem `.ods`), feita para leitura humana: linhas de título antes do cabeçalho técnico e notas explicativas no rodapé.
- Uma linha por escola, do Brasil inteiro (de 126 mil a 176 mil linhas). Para o Rio, filtrar `CO_MUNICIPIO` = 3304557.
- As 9 primeiras colunas são iguais nos 6 arquivos. As principais são `CO_ENTIDADE` (código INEP), `NO_ENTIDADE` (nome), `CO_MUNICIPIO` e `NO_DEPENDENCIA` (rede). As outras trazem os valores.
- A rede vem como **texto** (`Federal`, `Estadual`, `Municipal`, `Privada`), e não como código, como no ENEM.
- `NO_CATEGORIA` é a localização (`Urbana` ou `Rural`), apesar do nome.
- O cabeçalho técnico (a linha que começa com `NU_ANO_CENSO`) muda de lugar. O importador deve procurar essa linha, e não pular um número fixo:

  | Arquivo | Linha do cabeçalho | Escolas no Rio | Sem dado |
  |---|---|---|---|
  | AFD | 11 | 3.757 | `--` |
  | ATU | 9 | 3.704 | `--` |
  | HAD | 9 | 3.704 | célula vazia |
  | IRD | 11 | 3.325 | a escola não aparece |
  | TDI | 9 | 2.510 | `--` |
  | Taxas de rendimento | 9 | 2.511 | `--` |

- O nome da coluna de valor indica a etapa: `ED_INF` (infantil), `CRE` (creche), `PRE` (pré-escola), `FUN` (fundamental), `FUN_AI` (anos iniciais), `FUN_AF` (anos finais), `MED` (médio). Número depois da etapa é a série: `FUN_01` = 1º ano.
- No AFD, o final da coluna é o grupo de formação (`FUN_AF_CAT_1` = anos finais, grupo 1):

  | Grupo | Formação do docente |
  |---|---|
  | 1 | licenciatura (ou bacharelado com complementação pedagógica) na área da disciplina: é a **adequada** |
  | 2 | bacharelado na área da disciplina, sem complementação pedagógica |
  | 3 | licenciatura (ou bacharelado com complementação pedagógica) em outra área |
  | 4 | outra formação superior |
  | 5 | sem formação superior |

**Armadilhas:**
- AFD: a nota de 2014 só cita fundamental e médio, mas a planilha de 2025 traz também infantil e EJA
- HAD: "sem dado" é célula vazia, e não `--`.
- HAD: é uma média da escola. Um valor intermediário pode misturar turmas de meio período e de tempo integral.
- IRD: escola sem o indicador não aparece na planilha. Isso não quer dizer muita troca de professores: em geral, parece ser escola nova, sem 5 anos de Censo.
- Taxas de rendimento: o prefixo da coluna diz a taxa (`1_` = aprovação, `2_` = reprovação, `3_` = abandono).

**Limitações:**
- Todos esses indicadores são de contexto educacional e não medem qualidade educacional direta.
- Todos os dados são retirados do Censo, que é declarado pela própria escola.
- AFD: Não mede qualidade pedagógica nem de desempenho, somente a formação inicial (ignora pós-graduações e formação continuada). 
- ATU: Baseia-se na matrícula e não na frequência. Não indica qualidade de ensino. É uma média: pode esconder uma turma cheia e outra vazia.
- HAD: Não captura efetividade pedagógica. Mais horas na escola não quer dizer mais aula: inclui atividades complementares e AEE.
- IRD: Estabilidade não equivale a qualidade pedagógica. Escolas muito novas ficam sem o indicador, e as relativamente novas tendem a ter IRD menor, talvez por terem tido menos tempo para formar equipe
- TDI: Estar na idade certa não garante domínio dos conteúdos. Uma taxa alta pode ser de uma escola que acolhe alunos que se atrasaram em outra.
- Taxa de rendimento: Aprovação não mede qualidade, proficiência. Não leva em consideração aprovação automática, progressão continuada.


---

## INSE (nível socioeconômico)

**O que é:** Indicador de Nível Socioeconômico dos alunos da escola, calculado pelo INEP a partir do **questionário do aluno do SAEB 2023**. As perguntas tratam dos bens que a família tem em casa (geladeira, banheiros, quartos, celular com internet...) e da escolaridade dos pais ou responsáveis. Responderam os alunos do 5º e do 9º ano do fundamental e da 3ª/4ª série do médio, em escolas com pelo menos 10 alunos na série avaliada. O resultado é uma escala em 8 níveis: Nível I é o mais baixo e Nível VIII o mais alto. A descrição de cada nível está na nota técnica. **Uso no app: em dúvida.** Só existe para escolas públicas e pode não fazer sentido para a família. Fica documentado por enquanto.

**Onde baixar:** https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/indicadores-educacionais/nivel-socioeconomico
- Edição **2023**, e não 2025 como as outras fontes: o INSE vem do SAEB, que é aplicado a cada dois anos.
- Baixada em 2026-12-10. 
- Salvar em `data/raw/INSE/`. Vem um xlsx por nível (escolas, municípios, estados e Brasil) e a nota técnica em PDF (`indicador_nivel_socioeconomico_saeb_2023_nota_tecnica.pdf`).
- O arquivo por escola é `INSE_2023_escolas.xlsx`.

**Como é o arquivo:**
- Excel com duas abas: `INSE_ESC_2023` (os dados) e `Dicionário` (a explicação de cada coluna).
- O cabeçalho já está na **linha 1**, diferente do IDEB e dos indicadores educacionais, que têm linhas de título antes.
- Uma linha por escola, cerca de 70 mil no Brasil.
- A chave da escola é `ID_ESCOLA`. A rede vem em `TP_TIPO_REDE`: 1 = federal, 2 = estadual, 3 = municipal. **Não existe código para privada.**
- Colunas principais:
  - `MEDIA_INSE`: média do indicador dos alunos da escola.
  - `INSE_CLASSIFICACAO`: o nível, em texto (`Nível I` a `Nível VIII`).
  - `PC_NIVEL_1` a `PC_NIVEL_8`: % de alunos da escola em cada nível. Nível sem aluno pode vir como `0` ou como célula vazia: tratar as duas como 0.
  - `QTD_ALUNOS_INSE`: quantos alunos entraram no cálculo.
- O município vem em `CO_MUNICIPIO` (Rio = `3304557`).

**No Rio:**
- São 1.213 escolas: 947 municipais, 248 estaduais e 18 federais. Nenhuma privada.
- Todas estão em atividade no Censo 2025. Elas cobrem 1.213 das 1.914 escolas públicas em atividade (63%). As que faltam não têm as séries avaliadas ou têm menos de 10 alunos nelas.
- Os valores são concentrados: 869 escolas no Nível IV e 274 no Nível V. A média vai de 3,6 a 6,25.

**Limitações:**
- **Não dá para comparar pública com privada.** As escolas públicas fazem o SAEB todas (é censitário), mas as privadas fazem só por amostra, e o INEP não divulga o resultado por escola privada.
- É de 2023: os alunos de hoje não são os mesmos que responderam.
- Serve para ler o IDEB ao lado: um IDEB médio numa escola que atende alunos de nível socioeconômico mais baixo pode representar mais trabalho da escola do que o mesmo IDEB numa escola de nível mais alto.
- Cuidado ao mostrar para a família: o INSE descreve quem a escola atende, não a qualidade da escola. Se entrar no app, deve aparecer só como contexto, com uma frase explicando. Não deve entrar no match, nem servir para ordenar ou filtrar, e não pode virar rótulo ("escola nível II").

---

## Matriz de indicadores

<!--
Uma linha por indicador.
Uso no app: match (entra no cálculo) / ao lado (aparece como contexto) / fora.
Pergunta para decidir: uma escola pode ter um valor ruim aqui sem ser pior para a família?
-->

| Indicador | O que mede | Ano | Por escola? | Tem privada no Rio? | Uso no app |
|---|---|---|---|---|---|
| ATU | alunos por turma, em média | 2025 | sim | sim (1.875) | match |
| HAD | horas por dia na escola ou em atividades escolares | 2025 | sim | sim (1.875) | match |
| AFD | formação dos professores adequada à disciplina | 2025 | sim | sim (1.874) | match (só o grupo 1) |
| IRD | permanência dos professores na escola | 2025 | sim | sim (1.446) | fora da 1ª versão (difícil de explicar, não separa por etapa e prejudica escola nova) |
| TDI | alunos com 2 anos ou mais de atraso | 2025 | sim | sim (1.236) | ao lado |
| Taxas de rendimento | aprovação, reprovação e abandono | 2025 | sim | sim (1.236) | ao lado |
| INSE | nível socioeconômico dos alunos | 2023 | sim | não | em dúvida (se entrar, ao lado e só públicas) |
| IDEB | nota do SAEB × aprovação | 2025 | sim | não (aparecem, mas sem nota) | ao lado (só públicas) |
| ENEM | notas dos alunos nas provas (só ensino médio) | 2025 | sim (média calculada por mim) | sim (350; 340 com 10 alunos ou mais) | match (só ensino médio, com 10 alunos ou mais) |
| Infraestrutura (Censo) | o que a escola tem (colunas a escolher) | 2025 | sim | sim (1.983) | match |
| Tempo integral (Censo) | matrículas em tempo integral, por etapa | 2025 | sim | sim | filtro |

---

## Fontes que avaliei e não uso

- **SAEB 2025** (`data/raw/SAEB/saeb_2025_brasil_estados_municipios_censitario.xlsx`): os resultados vão só até o município, sem escola. A linha "Total - Federal, Estadual, Municipal e Privada" do Rio tem os mesmos números da linha só das públicas, porque a privada entra no SAEB só por amostra. O SAEB é a prova (português e matemática no 5º e 9º ano e na 3ª/4ª série do médio, a cada dois anos); o IDEB é um índice calculado a partir dela (nota do SAEB × aprovação, ver [IDEB por escola](#ideb-por-escola)). A planilha do IDEB por escola já traz a nota do SAEB de cada escola (`VL_NOTA_MATEMATICA_<ano>`, `VL_NOTA_PORTUGUES_<ano>`, `VL_NOTA_MEDIA_<ano>`), então o app pega o SAEB por ali. O que só o SAEB tem, como a % de alunos em cada nível de proficiência, não vem nem nesta planilha (que é por município) nem no IDEB. Esse dado existe nos microdados do SAEB (aluno a aluno, com o código da escola), mas os de 2025 ainda não saíram: os mais recentes são de 2023 (conferido em 2026-12-23). Ficou para uma possível 2ª versão: continua sendo só das públicas (as privadas são amostra), dá bastante trabalho (pesos amostrais, mínimo de alunos) e acrescenta pouco à nota que o IDEB já traz. Pode valer se o IDEB parecer abstrato demais para a família (um exemplo inventado: "62% aprenderam o adequado em matemática" é mais claro que "nota 5,8").
- **Guia das Escolas (O Globo)**: mapa interativo do jornal para comparar colégios de ensino fundamental e médio, com cerca de 190 escolas em 48 bairros do Rio (perto de 400 somando São Paulo). Traz mensalidade e filtro por faixa de preço (a edição de 2026 apontou reajuste médio perto de 8%, segundo o IBGE), ENEM comparado à média da cidade, infraestrutura do Censo Escolar e um questionário pedagógico de 25 perguntas respondido pelas escolas. Seria ótimo principalmente pela mensalidade, que nenhuma fonte pública tem, mas é conteúdo jornalístico protegido por direitos autorais, então não dá para copiar para o app. O ENEM e a infraestrutura vêm das mesmas fontes públicas que o app já usa.
- **Evolucional (ranking do ENEM)**: empresa de educação que publica um ranking das escolas pela média do ENEM, calculada a partir dos microdados do INEP. O app já calcula a própria média direto da fonte oficial (ver [ENEM](#enem-microdados)), sem depender da metodologia de um terceiro, e o INEP não recomenda usar o ENEM para ranking de escolas.
- **Pesquisa de Controle de Qualidade do Censo**: auditoria do INEP que visita uma amostra de escolas para conferir o que elas declararam no Censo. É antiga (edições 2011 e 2017) e amostral, e não diz quais escolas foram auditadas, então não ajuda a avaliar uma escola específica. Serve só para saber que o Censo tem alguma checagem (ver [Censo Escolar](#censo-escolar-microdados)).
- **Estimar mensalidade**: até onde sei, nenhuma base pública traz a mensalidade por escola. E uma estimativa não funcionaria: o preço depende de turno (integral, semi-integral ou meio período) e série, muito mais do que do bairro. A ideia para o futuro (fora da 1ª versão) é a **mensalidade colaborativa**: a família informa o valor que recebeu, sabendo que está contribuindo, e o app mostra só a faixa, quando houver relatos suficientes.
