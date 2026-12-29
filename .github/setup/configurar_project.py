#!/usr/bin/env python3
"""Configuração inicial do Project "Learning Hub". Uso único: pode ser apagado depois.

Pré-requisitos: gh instalado e `gh auth login --scopes project,repo`.
Uso: python3 .github/setup/configurar_project.py [--dry-run]

Pode ser executado de novo: reaproveita o que já existe e não sobrescreve campos preenchidos.
"""
import json
import subprocess
import sys
import time

DONO, REPO, PROJETO = "ericbky", "learning-hub", "Learning Hub"
DRY = "--dry-run" in sys.argv

LABELS = {
    "conteudo": ("1D76DB", "Conhecimento reutilizável"),
    "oportunidade": ("5319E7", "Concurso, seleção ou certificação"),
    "evento": ("D93F0B", "Prazo, prova, etapa ou resultado"),
}
P, B, A = "POUPEX", "BACEN", "ANPD"
# campo: (tipo, [(opção, cor)])
CAMPOS = {
    "Status": ("SINGLE_SELECT", [("A estudar", "GRAY"), ("Estudando", "BLUE"), ("Revisar", "YELLOW"), ("Concluído", "GREEN")]),
    "Oportunidades": ("MULTI_SELECT", [(P, "GREEN"), (B, "BLUE"), (A, "PURPLE"), ("PMDF", "RED"), ("Banco do Brasil", "YELLOW"), ("Caixa", "ORANGE"), ("PCDF", "GRAY")]),
    "Situação": ("SINGLE_SELECT", [("Monitorando", "GRAY"), ("Edital publicado", "BLUE"), ("Inscrito", "GREEN"), ("Encerrada", "RED")]),
    "Tipo de evento": ("SINGLE_SELECT", [("Inscrição", "BLUE"), ("Isenção", "PURPLE"), ("Pagamento", "ORANGE"), ("Prova", "RED"), ("Etapa", "YELLOW"), ("Resultado", "GREEN")]),
    "Disciplina": ("SINGLE_SELECT", [
        ("Bancos e Modelagem de Dados", "BLUE"), ("Engenharia de Dados", "ORANGE"), ("Programação", "YELLOW"),
        ("Estatística", "PURPLE"), ("Ciência de Dados e IA", "PINK"), ("BI e Visualização", "GREEN"),
        ("Governança e Segurança", "RED"), ("Regulação e Economia", "BLUE"), ("Direito e Ética", "GRAY"),
        ("Gestão e Institucional", "ORANGE"), ("Línguas e Raciocínio Lógico", "GREEN")]),
    "Prioridade": ("SINGLE_SELECT", [("Alta", "RED"), ("Média", "YELLOW"), ("Baixa", "GRAY")]),
    "Questões": ("NUMBER", None),
    "Acertos": ("NUMBER", None),
    "Data inicial": ("DATE", None),
    "Data final": ("DATE", None),
}

F_P = "https://www.poupex.com.br/institucional/wp-content/uploads/Edital-de-Abertura-de-Processo-Seletivo-no-8-2026.pdf"
F_B = "https://conhecimento.fgv.br/concursos/bcb26"
F_A = "https://www.cebraspe.org.br/concursos/anpd_26"

# título, opção, situação, corpo
OPORTUNIDADES = [
    ("POUPEX: Engenharia de Dados", P, "Edital publicado",
     f"- **Edital:** Processo Seletivo 8/2026, Perfil 2 (Analista Pleno, Engenheiro de Dados)\n- **Banca:** própria\n- **Página oficial:** {F_P}\n- **Consultado em:** 29/12/2026\n\nNão é concurso público: contratação pela CLT."),
    ("BACEN: Inteligência de Dados", B, "Edital publicado",
     f"- **Edital:** 1/2026, DOU de 28/12/2026, Seção 3 (Auditor, Perfil 3)\n- **Banca:** FGV\n- **Página oficial:** {F_B}\n- **Consultado em:** 29/12/2026"),
    ("ANPD: Dados e Regulação", A, "Edital publicado",
     f"- **Edital:** 1, de 18/12/2026, DOU de 21/12/2026, Seção 3 (Especialista, Cargo 1)\n- **Banca:** Cebraspe\n- **Página oficial:** {F_A}\n- **Consultado em:** 29/12/2026"),
] + [(t, o, "Monitorando", "Nenhum edital localizado para esta vaga em 29/12/2026. Sem datas confirmadas.")
     for t, o in [("PMDF", "PMDF"), ("Banco do Brasil: TI", "Banco do Brasil"), ("Caixa Econômica Federal: TI", "Caixa"), ("PCDF: Perito Criminal", "PCDF")]]

# opção, evento, tipo, início, fim, detalhes (tudo extraído dos editais)
EVENTOS = [
    (P, "Inscrições", "Inscrição", "2026-12-18", "2027-01-17", "Até 23h59 de 17/01/2027."),
    (P, "Avaliação curricular", "Etapa", "2027-01-18", "2027-01-22", "1ª etapa."),
    (P, "Resultado da avaliação curricular", "Resultado", "2027-01-22", "2027-01-22", "Inclui a convocação para a 2ª etapa."),
    (P, "Avaliação de conhecimentos", "Prova", "2027-02-01", "2027-02-02", "2ª etapa, na sede da POUPEX."),
    (P, "Resultado da avaliação de conhecimentos", "Resultado", "2027-02-12", "2027-02-12", "Inclui a convocação para a 3ª etapa."),
    (P, "Entrevista técnica e por competências", "Etapa", "2027-02-17", "2027-02-19", "3ª etapa."),
    (P, "Resultado final", "Resultado", "2027-02-22", "2027-02-22", "Mesmo dia da análise pela comissão interna (4ª etapa)."),
    (B, "Solicitação de isenção", "Isenção", "2027-01-04", "2027-01-06", "Das 16h de 04/01 às 18h de 06/01/2027. Item 5.2 do edital."),
    (B, "Inscrições", "Inscrição", "2027-01-04", "2027-02-04", "Das 16h de 04/01 às 18h de 04/02/2027. Item 4.1 do edital."),
    (B, "Prazo de pagamento", "Pagamento", "2027-02-05", "2027-02-05", "Último dia para pagar a GRU. Item 4.4 do edital."),
    (B, "Divulgação dos locais de prova", "Etapa", "2027-04-05", "2027-04-05", "A partir desta data. Item 9.1.3 do edital."),
    (B, "Provas objetiva e discursiva", "Prova", "2027-04-11", "2027-04-11", "Data provável, segundo o edital. Objetiva das 8h às 13h; discursiva das 16h às 20h (horário de Brasília)."),
    (A, "Solicitação de isenção", "Isenção", "2026-12-28", "2027-01-25", "Mesmo período das inscrições."),
    (A, "Inscrições", "Inscrição", "2026-12-28", "2027-01-25", "Confira os horários na página oficial."),
    (A, "Verificação e reenvio da foto", "Etapa", "2027-01-26", "2027-01-27", "Conferir o deferimento da foto e reenviar, se preciso."),
    (A, "Resultado provisório da isenção", "Resultado", "2027-02-03", "2027-02-05", "Recursos em 04 e 05/02/2027."),
    (A, "Resultado final da isenção", "Resultado", "2027-02-17", "2027-02-17", ""),
    (A, "Prazo de pagamento", "Pagamento", "2027-02-19", "2027-02-19", "Data final para pagar a taxa."),
    (A, "Edital de consulta aos locais de prova", "Etapa", "2027-04-02", "2027-04-02", ""),
    (A, "Provas objetivas e discursiva", "Prova", "2027-04-18", "2027-04-18", ""),
    (A, "Gabaritos preliminares", "Resultado", "2027-04-20", "2027-04-23", "Consulta individual. Recursos em 22 e 23/04/2027."),
    (A, "Resultado final das provas objetivas", "Resultado", "2027-05-19", "2027-05-19", ""),
    (A, "Resultado provisório da discursiva", "Resultado", "2027-07-12", "2027-07-12", ""),
]
FONTE = {P: F_P, B: F_B, A: F_A}

# título, disciplina, oportunidades, escopo (conforme os programas dos editais)
CONTEUDOS = [
    ("SQL", "Bancos e Modelagem de Dados", [P, B, A], "Consultas, junções, agregação, funções de janela, CTEs, DDL e DML, planos de execução e otimização."),
    ("Modelagem de dados relacional e dimensional", "Bancos e Modelagem de Dados", [P, B, A], "Entidade-relacionamento, normalização, fatos e dimensões, esquema estrela, granularidade."),
    ("Bancos de dados relacionais e NoSQL", "Bancos e Modelagem de Dados", [P, B, A], "Conceitos, ACID, índices, chaves, visões. NoSQL é cobrado explicitamente no BACEN."),
    ("Arquiteturas de dados: DW, data lake e lakehouse", "Bancos e Modelagem de Dados", [P, B, A], "Data warehouse, data mart, data lake, lakehouse, data mesh e arquitetura medalhão."),
    ("ETL, ELT e pipelines de dados", "Engenharia de Dados", [P, B], "Ingestão, integração por APIs e arquivos, orquestração com Airflow, reprocessamento e monitoramento."),
    ("Big Data e processamento distribuído", "Engenharia de Dados", [P, B, A], "Conceitos de Big Data; Spark e PySpark (POUPEX e BACEN); Hadoop e Kafka (BACEN)."),
    ("Computação em nuvem", "Engenharia de Dados", [P, B], "Modelos de serviço, serviços analíticos gerenciados; Azure na POUPEX."),
    ("Microsoft Fabric", "Engenharia de Dados", [P], "OneLake, Lakehouse, Warehouse e integração com Power BI."),
    ("Python para dados", "Programação", [P, B, A], "Estruturas, funções, módulos, exceções, manipulação e análise de dados."),
    ("R para dados", "Programação", [B], "tidyverse, data.table, ggplot2 e pacotes de modelagem."),
    ("Git, testes e CI/CD", "Programação", [P, B], "Versionamento, testes, integração e entrega contínuas, contêineres."),
    ("Probabilidade, estatística e inferência", "Estatística", [B, A], "Descritiva, distribuições, amostragem, intervalos de confiança, testes de hipóteses e regressão."),
    ("Econometria, séries temporais e inferência causal", "Estatística", [B], "ARIMA, dados em painel, sobrevivência, diferenças-em-diferenças e valores extremos."),
    ("Aprendizado de máquina", "Ciência de Dados e IA", [B, A], "Supervisionado e não supervisionado, validação, métricas, sobreajuste e explicabilidade."),
    ("Redes neurais, PLN e IA generativa", "Ciência de Dados e IA", [B, A], "CNN, RNN, transformers, LLMs, embeddings, RAG, prompts e agentes."),
    ("BI e visualização de dados", "BI e Visualização", [P, B, A], "Painéis, indicadores e análise exploratória; Power BI e DAX no BACEN."),
    ("Governança e qualidade de dados", "Governança e Segurança", [P, B, A], "Dimensões de qualidade, papéis, metadados, linhagem; DAMA-DMBOK no BACEN."),
    ("LGPD e proteção de dados pessoais", "Governança e Segurança", [B, A], "Lei 13.709/2018: princípios, bases legais, direitos, agentes, incidentes e sanções."),
    ("Segurança da informação", "Governança e Segurança", [P, B], "Controle de acesso, integridade e rastreabilidade; criptografia, Zero Trust e ISO 27001 no BACEN."),
    ("Regulação e agências reguladoras", "Regulação e Economia", [A], "Teorias da regulação, Lei 13.848/2019, agenda regulatória, AIR e regulação responsiva."),
    ("Microeconomia e economia do setor público", "Regulação e Economia", [A], "Estruturas de mercado, falhas de mercado e funções do governo."),
    ("Ambiente digital: ECA Digital e Marco Civil", "Direito e Ética", [A], "Lei 15.211/2025, Lei 12.965/2014 e decretos citados no edital; obrigações das plataformas."),
    ("Direito administrativo", "Direito e Ética", [A], "Atos, poderes, organização, controle, processo administrativo e acesso à informação."),
    ("Ética, Lei 8.112 e improbidade", "Direito e Ética", [B, A], "Deveres do servidor, conflito de interesses e Lei 8.429/1992; Lei Anticorrupção no BACEN."),
    ("Inteligência de decisão e setor público", "Gestão e Institucional", [B], "Análise multicritério, otimização, simulação, políticas públicas, projetos e processos."),
    ("Conhecimentos institucionais FHE e POUPEX", "Gestão e Institucional", [P], "História, natureza jurídica, propósito, estratégia, produtos e governança."),
    ("Língua portuguesa", "Línguas e Raciocínio Lógico", [P, B, A], "Interpretação, gramática, coesão e reescrita; redação oficial na POUPEX e na ANPD."),
    ("Língua inglesa", "Línguas e Raciocínio Lógico", [B], "Compreensão e interpretação de textos."),
    ("Raciocínio lógico e matemático", "Línguas e Raciocínio Lógico", [B], "Proposições, conjuntos, proporções, contagem, probabilidade e geometria básica."),
]
PRIORIDADE = {3: "Alta", 2: "Média", 1: "Baixa"}

# nome, layout, filtro, campos visíveis, agrupar, colunas do board, ordenar
VIEWS = [
    ("Calendário", "roadmap", "label:evento,conteudo has:data-inicial", None, "Parent issue", None, "Data inicial"),
    ("Kanban", "board", "label:conteudo", ["Title", "Disciplina", "Oportunidades", "Prioridade"], None, "Status", None),
    ("Conteúdos", "table", "label:conteudo", ["Title", "Status", "Oportunidades", "Prioridade", "Questões", "Acertos", "Data inicial", "Data final"], "Disciplina", None, "Prioridade"),
    ("Oportunidades", "table", "label:oportunidade", ["Title", "Situação", "Oportunidades", "Sub-issues progress"], "Situação", None, None),
    ("Métricas", "table", "label:conteudo", ["Title", "Questões", "Acertos", "Status", "Oportunidades"], "Disciplina", None, None),
]


def gh(*args, entrada=None):
    r = subprocess.run(["gh", "api", *args], input=json.dumps(entrada) if entrada is not None else None,
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"gh api {args[0]}: {r.stderr.strip()} {r.stdout[:400]}")
    return json.loads(r.stdout) if r.stdout.strip() else None


def gql(q, **v):
    return gh("graphql", "--input", "-", entrada={"query": q, "variables": v})["data"]


Q_BASE = """query($d:String!,$r:String!){ repository(owner:$d,name:$r){ id isPrivate labels(first:100){nodes{id name}} }
  user(login:$d){ id databaseId projectsV2(first:50){nodes{id number title url closed}} } }"""
Q_CAMPOS = """query($p:ID!){ node(id:$p){ ... on ProjectV2 { fields(first:50){ nodes{
  ... on ProjectV2Field{id databaseId name}
  ... on ProjectV2IterationField{id databaseId name}
  ... on ProjectV2SingleSelectField{id databaseId name opcoes:options{id name}}
  ... on ProjectV2MultiSelectField{id databaseId name opcoes:multiSelectOptions{id name}} }}
  views(first:50){nodes{id name}} }}}"""
Q_ISSUES = """query($d:String!,$r:String!,$c:String){ repository(owner:$d,name:$r){
  issues(first:100,after:$c,states:[OPEN,CLOSED]){ pageInfo{hasNextPage endCursor} nodes{id title} }}}"""
M_PROJETO = "mutation($i:CreateProjectV2Input!){createProjectV2(input:$i){projectV2{id number title url}}}"
M_LINK = "mutation($i:LinkProjectV2ToRepositoryInput!){linkProjectV2ToRepository(input:$i){repository{id}}}"
M_CAMPO = "mutation($i:CreateProjectV2FieldInput!){createProjectV2Field(input:$i){clientMutationId}}"
M_ALTERA = "mutation($i:UpdateProjectV2FieldInput!){updateProjectV2Field(input:$i){clientMutationId}}"
M_ISSUE = "mutation($i:CreateIssueInput!){createIssue(input:$i){issue{id}}}"
M_ITEM = """mutation($i:AddProjectV2ItemByIdInput!){addProjectV2ItemById(input:$i){item{id
  fieldValues(first:50){nodes{
  ... on ProjectV2ItemFieldDateValue{field{...n}}
  ... on ProjectV2ItemFieldSingleSelectValue{field{...n}}
  ... on ProjectV2ItemFieldMultiSelectValue{field{...n}} }}}}}
  fragment n on ProjectV2FieldConfiguration{ ... on ProjectV2FieldCommon{name} }"""
M_DEL_VIEW = "mutation($i:DeleteProjectV2ViewInput!){deleteProjectV2View(input:$i){clientMutationId}}"


def m_valores(n):
    """Uma mutação com n atualizações de campo, para reduzir chamadas."""
    v = ",".join(f"$i{k}:UpdateProjectV2ItemFieldValueInput!" for k in range(n))
    return f"mutation({v}){{" + " ".join(
        f"m{k}:updateProjectV2ItemFieldValue(input:$i{k}){{clientMutationId}}" for k in range(n)) + "}"


def itens():
    """Todas as issues: título, label, corpo, título da issue-pai, valores dos campos."""
    pais = {op: t for t, op, _, _ in OPORTUNIDADES}
    for t, op, sit, corpo in OPORTUNIDADES:
        yield t, "oportunidade", corpo, None, {"Situação": sit, "Oportunidades": [op]}
    for op, t, tipo, ini, fim, det in EVENTOS:
        corpo = f"- **Fonte oficial:** {FONTE[op]}\n- **Horário e detalhes:** {det or 'conforme cronograma do edital.'}\n- **Consultado em:** 29/12/2026"
        yield f"[{op}] {t}", "evento", corpo, pais[op], {"Tipo de evento": tipo, "Oportunidades": [op], "Data inicial": ini, "Data final": fim}
    for t, disc, ops, escopo in CONTEUDOS:
        corpo = f"## Escopo\n\n{escopo}\n\n## Anotações\n\n## Referências\n\n## Dificuldades e feedbacks\n"
        yield t, "conteudo", corpo, None, {"Status": "A estudar", "Disciplina": disc, "Oportunidades": ops, "Prioridade": PRIORIDADE[len(ops)]}


def adicionar(projeto, issue):
    """Adiciona a issue ao Project ou devolve o item existente."""
    for tentativa in range(4):
        try:
            return gql(M_ITEM, i={"projectId": projeto, "contentId": issue})["addProjectV2ItemById"]["item"]
        except RuntimeError as e:
            # o workflow nativo de sub-issues pode adicionar o mesmo item ao mesmo tempo
            if "already exists" not in str(e) or tentativa == 3:
                raise
            time.sleep(2)


def valor(campo, v):
    if isinstance(v, list):
        ids = {o["name"]: o["id"] for o in campo["opcoes"]}
        return {"multiSelectOptionIds": [ids[x] for x in v]}
    if "opcoes" in campo:
        return {"singleSelectOptionId": next(o["id"] for o in campo["opcoes"] if o["name"] == v)}
    return {"date": v}


def main():
    todos = list(itens())
    if DRY:
        for t, label, _, pai, campos in todos:
            print(f"{label:13} {t} | {campos}" + (f" | pai: {pai}" if pai else ""))
        print(f"\n{len(todos)} issues, {len(CAMPOS)} campos, {len(VIEWS)} views")
        return

    base = gql(Q_BASE, d=DONO, r=REPO)
    repo, dono = base["repository"], base["user"]
    labels = {x["name"]: x["id"] for x in repo["labels"]["nodes"]}
    for nome, (cor, desc) in LABELS.items():
        if nome not in labels:
            labels[nome] = gh(f"repos/{DONO}/{REPO}/labels", "--input", "-", entrada={"name": nome, "color": cor, "description": desc})["node_id"]

    proj = next((p for p in dono["projectsV2"]["nodes"] if p["title"] == PROJETO and not p["closed"]), None)
    novo = proj is None
    if novo:
        proj = gql(M_PROJETO, i={"ownerId": dono["id"], "title": PROJETO})["createProjectV2"]["projectV2"]
    gql(M_LINK, i={"projectId": proj["id"], "repositoryId": repo["id"]})
    print("Project:", proj["url"])

    def ler():
        n = gql(Q_CAMPOS, p=proj["id"])["node"]
        return {f["name"]: f for f in n["fields"]["nodes"] if f}, n["views"]["nodes"]

    campos, _ = ler()
    for nome, (tipo, opcoes) in CAMPOS.items():
        extra = {}
        if opcoes:
            chave = "multiSelectOptions" if tipo == "MULTI_SELECT" else "singleSelectOptions"
            extra[chave] = [{"name": o, "color": c, "description": ""} for o, c in opcoes]
        if nome not in campos:
            gql(M_CAMPO, i={"projectId": proj["id"], "name": nome, "dataType": tipo, **extra})
        elif nome == "Status" and novo:  # só troca as opções padrão num project recém-criado
            gql(M_ALTERA, i={"fieldId": campos[nome]["id"], **extra})
    campos, views = ler()
    faltam = [f"{n}: {o}" for n, (_, ops) in CAMPOS.items() for o, _ in ops or []
              if o not in {x["name"] for x in campos[n].get("opcoes", [])}]
    if faltam:
        sys.exit("Opções ausentes no Project (crie-as na interface e rode de novo): " + "; ".join(faltam))
    print("Campos: ok")

    existentes, cursor = {}, None
    while True:
        pg = gql(Q_ISSUES, d=DONO, r=REPO, c=cursor)["repository"]["issues"]
        existentes.update({x["title"]: x["id"] for x in pg["nodes"]})
        if not pg["pageInfo"]["hasNextPage"]:
            break
        cursor = pg["pageInfo"]["endCursor"]
    for k, (titulo, label, corpo, pai, vals) in enumerate(todos, 1):
        if titulo not in existentes:
            entrada = {"repositoryId": repo["id"], "title": titulo, "body": corpo, "labelIds": [labels[label]]}
            if pai:
                entrada["parentIssueId"] = existentes[pai]
            existentes[titulo] = gql(M_ISSUE, i=entrada)["createIssue"]["issue"]["id"]
            time.sleep(1)  # respeita o limite secundário de criação de conteúdo do GitHub
        item = adicionar(proj["id"], existentes[titulo])
        cheios = {x["field"]["name"] for x in item["fieldValues"]["nodes"] if x}
        novos = {c: v for c, v in vals.items() if c not in cheios}
        if novos:
            gql(m_valores(len(novos)), **{f"i{n}": {"projectId": proj["id"], "itemId": item["id"], "fieldId": campos[c]["id"], "value": valor(campos[c], v)}
                                         for n, (c, v) in enumerate(novos.items())})
        print(f"[{k}/{len(todos)}] {titulo}")

    nomes = {v["name"] for v in views}
    ident = lambda c: campos[c]["databaseId"]
    falhas = []
    for nome, layout, filtro, visiveis, grupo, colunas, ordem in VIEWS:
        if nome in nomes:
            continue
        corpo = {"name": nome, "layout": layout, "filter": filtro}
        if visiveis:
            corpo["visible_fields"] = [ident(c) for c in visiveis if c in campos]
        if grupo and grupo in campos:
            corpo["group_by"] = [ident(grupo)]
        if colunas:
            corpo["vertical_group_by"] = [ident(colunas)]
        if ordem:
            corpo["sort_by"] = [[ident(ordem), "asc"]]
        try:
            gh(f"users/{DONO}/projectsV2/{proj['number']}/views", "--input", "-", entrada=corpo)
            print("View:", nome)
        except RuntimeError as e:
            falhas.append(nome)
            print("FALHOU a view", nome, "->", e)
    if novo and not falhas:  # remove só a view vazia que o GitHub cria junto com o project
        for v in views:
            if v["name"] == "View 1":
                gql(M_DEL_VIEW, i={"viewId": v["id"]})
    sys.exit(f"Views a criar manualmente: {falhas}" if falhas else None)


if __name__ == "__main__":
    main()
