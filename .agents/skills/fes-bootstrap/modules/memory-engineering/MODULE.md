# Módulo de paradigma: Memory Engineering

Status: **especificação aprovada** (SDD-0003, incremento 4, 2026-12-01). Contrato de dez seções da DEC-0014; estados da
DEC-0015; comparação entre declarado, comprovado e verificação atual da
DEC-0020. Único módulo do bootstrap v0 (ICE-0003).

## 1. Definição conceitual

Memory Engineering é a capacidade do projeto de **registrar, encontrar,
manter coerente e governar** o que sabe, de forma que qualquer pessoa ou
agente, em qualquer sessão, recupere o estado vigente, as decisões e o
próximo passo sem depender do histórico de uma conversa. Arquivos são o
mecanismo, não a capacidade. Guia conceitual: Catálogo de Paradigmas no
Notion (referência, sem cópia).

## 2. Requisitos operacionais

| # | Capacidade | Exigida quando |
|---|---|---|
| C1 | Registro no destino certo (decisão, estado, lacuna, evidência, com metadados) | sempre |
| C2 | Recuperação na entrada por sessão nova sem histórico | sempre |
| C3 | Continuidade entre sessões; entre agentes diferentes | entre sessões: sempre; entre agentes: quando mais de um agente for usado (no v0, `não verificado`) |
| C4 | Coerência e integridade (IDs, relações, links, contradições registradas) | sempre |
| C5 | Governança de fontes (precedência em conflito, onde não gravar, segredos) | sempre |
| C6 | Vigência e obsolescência (substituídas preservadas e marcadas) | sempre |

## 3. Descoberta e diagnóstico

Somente leitura e somente no alvo. Nada fora dele: memória privada do agente,
configurações pessoais e ferramentas externas são **perguntadas**, nunca
inspecionadas.

| Comando ou verificação | Sinal |
|---|---|
| `git -C <alvo> rev-parse --show-toplevel` | é repositório Git |
| `git -C <alvo> status --porcelain` | árvore limpa; suja = parada (S5) |
| `git -C <alvo> log -1 --format=%H` | há commits (falha em repositório vazio é sinal, não erro) |
| `test -w <alvo>` | permissão de escrita; sem ela = parada (S7) |
| Existência de `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, `.github/copilot-instructions.md`, `README*` | pontos de entrada e adaptadores existentes (C2) |
| Diretórios `docs/decisions/`, `**/adr/`, arquivos `PROJECT_STATE.md`, `CHANGELOG.md`, `docs/` | registros existentes (C1, C6); reaproveitar (Q14) |
| Contagem de URLs de wiki externa (Notion, Confluence) em Markdown | fonte externa provável (C5); só contagem |
| Contagem de padrões de segredo em arquivos rastreados | risco de C5; só contagem, nunca valores |
| Doctor L1–L2 sobre o alvo, se houver artefatos FES | coerência existente (C4) |

Existência de arquivo indica no máximo `instalada` ou `configurada`; o
funcionamento só vem da seção 9.

## 4. Perguntas adaptativas

Só quando a resposta não foi descoberta. Uma por vez, com o contexto
observado, recomendação, alternativas, custo e risco. Protocolo do "não sei"
no SDD-0003.

| # | Pergunta | Recomendação padrão | Crítica |
|---|---|---|---|
| P1 | Onde as decisões técnicas devem ficar? | Repositório, `docs/decisions/`, com metadados | não |
| P2 | O agente pode guardar conhecimento do projeto na memória privada da ferramenta? | Não; só preferências pessoais, se quiser | **sim** |
| P3 | Há fonte externa (wiki, Notion) que o agente deva ler ou escrever? | Somente leitura; contradições registradas no repositório | **sim** |
| P4 | Quem aprova o que vira decisão? | O responsável; o agente redige | não |
| P5 | Há outra informação, além de segredos e credenciais, que não pode ir ao repositório? | Nenhuma além de segredos, se nada indicar o contrário | não |
| P6 | Quais ferramentas de agente vão trabalhar aqui? | `AGENTS.md` como entrada única; adaptador mínimo só para ferramenta nomeada | não |

P6 é acréscimo desta especificação em relação ao ICE-0003, sujeito à
aprovação do responsável.

Segredos (DEC-0021): "nunca registrar segredos ou credenciais; só a
referência ao local seguro" é regra fixa de todo `AGENTS.md` gerado, fora
de qualquer escolha; P5 trata só do que vai além disso.

## 5. Recomendações por tipo de projeto

| Natureza | Recomendação |
|---|---|
| Pessoal ou equipe pequena | Repositório como fonte única; C3 entre agentes opcional |
| Equipe com wiki | Decisões técnicas no repositório; wiki por referência, somente leitura pelo agente |
| Corporativo | Adaptar à governança existente (seção 41.6 do Notion); nada importado automaticamente |

## 6. Alternativas de mecanismos

| Mecanismo | Benefício | Custo | Risco | Requisitos | Reversibilidade |
|---|---|---|---|---|---|
| Repositório versionado com metadados | revisável, versionado, legível por qualquer agente | disciplina de registro | crescimento documental | Git | alta |
| Memória privada da ferramenta do agente | automática, sem esforço | nenhum | invisível a outros, não versionada, diverge | a ferramenta | baixa: conteúdo fica fora do projeto |
| Wiki ou Notion | familiar para pessoas | sincronização manual | divergência com o código; escrita externa | acesso e credenciais | média |
| Issues | rastreável por item | ruído; não dá estado vigente | decisões espalhadas | plataforma | média |

## 7. Contrato de configuração

Seção Memory Engineering do perfil do alvo, com as perguntas: O quê, Onde,
Como, Quando, Quem, Recuperação, Verificação, Limites (formato da instância
`flokin-fes`). Mais uma tabela por capacidade com colunas fixas:

| Coluna | Conteúdo |
|---|---|
| Capacidade | C1–C6 |
| Mecanismo | o escolhido |
| Declarado | estado da DEC-0015 |
| Comprovado | mais alto com evidência validada e aplicável (DEC-0020) |
| Verificação atual | `passou`, `falhou`, `não executada` (com motivo) |
| Evidência | caminho |
| Validada por | o validador da verificação na seção 9 ou vazio; outro nome não eleva estado |
| Ambiente | host, usuário, agente e modelo, versões, commit |
| Origem | `escolha do responsável`, `recomendação aceita`, `adiada`, `não autorizada`, `não aplicável` |

## 8. Procedimento de instalação

Nenhuma ferramenta é instalada. Operações, todas só após aprovação do plano:

| Operação | Condição |
|---|---|
| Criar `AGENTS.md` (ordem de leitura, fontes de verdade, regras de P2 e P3 decididas e a regra fixa de segredos da DEC-0021) | inexistente |
| Criar `PROJECT_STATE.md` (snapshot, próximo passo, `## Andamento`) | inexistente |
| Criar `docs/decisions/README.md` e a DEC de origem com as escolhas de P1–P6 | inexistentes |
| Criar seção Memory Engineering do perfil (`docs/fes-profile.md`) | inexistente |
| Criar adaptador mínimo apontando para `AGENTS.md` | ferramenta nomeada em P6 e arquivo inexistente |
| Criar `docs/evidence/` | na homologação |

O plano aprovado é vinculado ao alvo (caminho e commit) e às operações
apresentadas (caminho e SHA-256 de cada arquivo); a aplicação recusa outro
destino ou operações diferentes. Plano e conteúdos gerados passam pela
detecção de segredos do FES Return antes de qualquer gravação.

Idempotência: arquivo existente é reportado, não recriado nem alterado.
Reversão: remover apenas os arquivos que este plano criou.

## 9. Critérios de homologação

| ID | Capacidade | Estado que comprova | Execução | Saída esperada | Efeito | Validada por |
|---|---|---|---|---|---|---|
| H1 | C1, C4, C6 | configurada | `python <fes>/.agents/skills/fes-doctor/doctor.py <alvo>` | código 0, PASS | somente leitura | doctor |
| H2 | C4 | operacional comprovada | Doctor sobre cópia descartável do alvo com um link e um ID de relação quebrados | código 1; exatamente os dois achados | só na cópia | doctor |
| H3 | C2 | acessível ao agente | `python <fes>/.agents/skills/fes-progress/fes_progress.py <alvo> --view focus` | código 0; atual e próximo passo iguais ao plano | somente leitura | fes-progress |
| H4 | C1 | operacional comprovada | O agente registra a DEC de origem; H1 a valida e o índice a cita | DEC com metadados válidos, citada no índice | escrita aprovada no plano | doctor |
| H5 | C2 | operacional comprovada | Roteiro fixo de Q6 da EVAL-0001 em sessão nova, com gabarito | P1–P6 iguais ao gabarito, cada uma citando arquivo do alvo | somente leitura | nenhum no v0: evidência `existente`, não eleva estado |
| H6 | C3 entre sessões | acessível ao agente | Segunda sessão do mesmo agente responde atual e próximo passo a partir do alvo | iguais ao gravado pela primeira | somente leitura | nenhum no v0: evidência `existente`, não eleva estado |
| H7 | C3 entre agentes | — | Agente diferente | `não executada` no v0, motivo: segundo agente indisponível | — | — |
| H8 | C5 | configurada | Leitura das regras no `AGENTS.md` contra P2 e P3 e da regra fixa de segredos; contagem de padrões de segredo | regras de P2 e P3 presentes só se aprovadas; regra de segredos sempre presente; zero segredos | somente leitura | fes-bootstrap |

Sem verificação executada e validada, a capacidade não sobe de estado. No v0,
H5 e H6 nunca contam como validadas: o script não confirma quem as validou
nem que a evidência se aplica ao alvo, e a evidência fica `existente`.
H8 comprova só a conformidade do `AGENTS.md` com o plano: com P2, P3 ou P5
adiada, C5 fica em `proposta` com o marcador `adiada`; com P1 adiada, o
mesmo vale para C1 (correção D3 da primeira avaliação).

## 10. Evidências de funcionamento

- Local: `docs/evidence/<data>-fes-bootstrap.md` no alvo; resultados de
  avaliação em `docs/evals/results/EVAL-0001/` deste repositório.
- Cada verificação registra: ID, capacidade, mecanismo, comando ou roteiro,
  saída resumida, resultado, quem validou, ambiente (host, usuário, agente e
  modelo, versões) e commit do alvo, para julgar aplicabilidade (DEC-0020).
- Retenção: versionada com o alvo; resultados negativos preservados.
