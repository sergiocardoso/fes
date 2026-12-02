<p align="center">
  <img src="assets/fes.png" alt="FES — Flokin Engineering System" width="180">
</p>

<h1 align="center">Flokin Engineering System (FES)</h1>

<p align="center"><strong>Um framework de engenharia orientado por evidências para desenvolvimento de software AI-native.</strong></p>

<p align="center">Memória de projeto · Engenharia de contexto · Continuidade entre agentes · Governança humana</p>

<p align="center">
  <a href="LICENSE"><img alt="Licença: Apache 2.0" src="https://img.shields.io/badge/License-Apache%202.0-blue.svg"></a>
  <img alt="Python 3.14" src="https://img.shields.io/badge/Python-3.14-3776AB.svg">
  <img alt="Versão 0.1.0-alpha" src="https://img.shields.io/badge/Version-0.1.0--alpha-orange.svg">
  <img alt="Arquitetura neutra em relação a agentes" src="https://img.shields.io/badge/Architecture-Agent--neutral-555.svg">
</p>

<p align="center"><a href="README.md">English</a> · <a href="docs/quickstart.md">Guia rápido</a> · <a href="docs/architecture.md">Arquitetura</a> · <a href="docs/evaluation.md">Avaliação</a></p>

---

> **Agentes são substituíveis. O conhecimento do projeto deve permanecer.**

O FES é um framework open source de engenharia desenvolvido para ajudar humanos e agentes de codificação a trabalhar sobre o mesmo projeto de software ao longo de sessões, ferramentas e ciclos de desenvolvimento. Ele combina conhecimento versionado no repositório, decisões explícitas, instruções estruturadas para agentes e verificações determinísticas.

O objetivo não é fazer um LLM lembrar de tudo. É projetar um ambiente de engenharia no qual as informações necessárias para tomar a próxima decisão sejam encontráveis, versionadas e verificáveis, sem depender da memória de um agente específico.

**Versão pretendida: `v0.1.0-alpha`.** A primeira implementação concentra-se em Memory Engineering. Doctor, Progress e Return estão integrados e testados; Bootstrap e Doctor L4 continuam experimentais. Continuidade entre agentes e ganhos mensuráveis de eficiência ainda não foram demonstrados.

## O problema: programar é apenas uma parte da engenharia

Agentes de codificação conseguem gerar implementações, testes e documentação. Mas um projeto é mais do que o código produzido durante uma conversa.

Quando uma sessão termina, o próximo engenheiro ou agente precisa recuperar a intenção da implementação, as decisões que a restringem, o que foi realmente testado e o que continua pendente. Se essas informações estiverem apenas no histórico de chats ou na memória privada de uma ferramenta, a continuidade se torna frágil.

| Problema recorrente | Resposta proposta pelo FES |
|---|---|
| Contexto reconstruído a partir de conversas longas | Entrada explícita, estado vigente e decisões relacionadas |
| Decisões arquiteturais esquecidas entre sessões | Registros de decisão versionados no repositório |
| Agente propõe mudanças antes de compreender o projeto | Diagnóstico somente leitura e consultoria antes da aprovação |
| Documento gerado é confundido com capacidade operacional | Estado declarado separado do estado comprovado |
| Executor declara sucesso sem evidência suficiente | Verificações determinísticas, evidências de testes e revisão independente como prática de engenharia |
| Projeto existente é sobrescrito por configuração genérica | Modo ADOPT não destrutivo e proposta explícita de migração |
| Trabalho se prolonga sem critério claro de parada | Escopo, critérios de aceite, próximo passo e gates humanos |

O FES trata essas situações como problemas do sistema de engenharia, não apenas da qualidade dos prompts.

## Princípios de engenharia

1. **Memória nativa do repositório.** O conhecimento técnico deve acompanhar o projeto, sob controle de versão. A memória privada do agente não é a fonte canônica das decisões.
2. **Descoberta progressiva de contexto.** Começar pelo `AGENTS.md`, seguindo referências para o estado, decisões relevantes, especificações e evidências. Evitar carregar indiscriminadamente todo o repositório.
3. **Separação entre julgamento e verificação.** Usar agentes para interpretação, consultoria e raciocínio; usar código determinístico onde um contrato possa ser verificado mecanicamente.
4. **Evidência antes da afirmação.** Uma capacidade não é operacional apenas porque existe um arquivo de configuração ou uma skill. Seu estado precisa de evidência aplicável.
5. **Autonomia sob controle humano.** O agente pode recomendar e executar dentro do escopo aprovado. Recomendar não significa receber autorização.
6. **Adoção proporcional.** Reaproveitar o que o projeto já possui. Introduzir somente artefatos e controles que resolvam problemas reais.
7. **Portabilidade por design.** Manter instruções canônicas independentes de modelo ou fornecedor. Validar a compatibilidade real antes de declará-la.

## Como o FES se relaciona com as práticas de engenharia de IA

O FES reúne disciplinas consolidadas de engenharia de software e abordagens emergentes de desenvolvimento com agentes. A tabela descreve o modelo de engenharia, não uma afirmação de que cada disciplina possui um módulo automatizado próprio no FES.

| Prática | Papel no sistema de engenharia |
|---|---|
| **AI-Native Software Engineering** | Tratar agentes como participantes do processo de engenharia: projetar repositório, fluxo de trabalho e controles para a colaboração entre humanos e agentes desde o início, não como acréscimo posterior. |
| **Agentic Engineering** | Projetar como agentes planejam, agem e reportam dentro de escopo, permissões e checkpoints definidos, em vez de usá-los como geradores isolados de código. |
| **Intent-Driven Development** | Estabelecer resultado, restrições e propósito antes da implementação. |
| **Investigação estruturada (ICE)** | Separar fatos, hipóteses, alternativas e questões abertas antes de escolher uma solução. |
| **Spec-Driven Development (SDD)** | Traduzir intenção em especificação proporcional, contratos e critérios de aceite. |
| **Test-Driven Development (TDD)** | Conduzir a implementação com testes executáveis e proteger contra regressões. |
| **Evaluation-Driven Development (EDD)** | Definir cenários e critérios antes de avaliar comportamentos de agentes; preservar resultados negativos. |
| **Harness Engineering** | Projetar as instruções, ferramentas, permissões, checkpoints e feedback ao redor do agente. |
| **Context Engineering** | Tornar o contexto relevante encontrável no momento certo, em vez de assumir que mais contexto é sempre melhor. |
| **Memory Engineering** | Dar às decisões técnicas, ao estado e às evidências um lugar durável fora do contexto transitório do modelo. |
| **Agent Legibility** | Estruturar o conhecimento para que um novo agente consiga encontrá-lo e interpretá-lo. |
| **Independent Verification** | Revisar entregas importantes em contexto separado, usando contratos e evidências em vez da confiança do executor. |
| **Flokin Anti-Piração** | Prática de controle de escopo: distinguir bloqueadores reais de achados não bloqueantes e parar quando a entrega acordada estiver concluída. |

**Limite da implementação:** a v0.1 entrega um único módulo de paradigma no Bootstrap, Memory Engineering. As demais práticas orientam o design e o processo de desenvolvimento do FES; não são módulos automatizados individuais ou certificações nesta versão.

## Arquitetura: raciocínio de agentes + ferramentas determinísticas

```mermaid
flowchart TD
    H[Humano / responsável] -->|Intenção e aprovação| A[Agente de codificação]
    A -->|Descobrir contexto relevante| M[Memória versionada do projeto]
    M -->|Estado, decisões e evidências| A
    A -->|Diagnosticar e propor| B[FES Bootstrap]
    H -->|Aprovar plano| B
    B -->|Criar artefatos ausentes| M
    A -->|Solicitar verificação| D[FES Doctor]
    M --> D
    M --> P[FES Progress]
    D -->|Achados| A
    P -->|Progresso declarado| A
    A --> R[FES Return]
    R -->|Retorno estruturado| H
    H -->|Próxima missão aprovada| A
```

A arquitetura separa deliberadamente três responsabilidades:

- **Camada de agentes:** o LLM interpreta contexto, entrevista o responsável, propõe um plano e prepara o retorno.
- **Camada determinística:** ferramentas Python inspecionam artefatos, validam contratos, calculam impressões digitais, geram relatórios e realizam operações explicitamente aprovadas.
- **Camada de conhecimento:** Markdown versionado no Git, metadados estruturados e evidências permitem continuidade sem exigir um serviço externo de conhecimento.

O FES não é um runtime de LLM, agente de codificação autônomo ou serviço de orquestração. Você utiliza seu próprio agente. As ferramentas não exigem chave de API de modelos; o agente escolhido pode possuir suas próprias exigências de conta, rede e custos.

## Os quatro componentes

| Componente | Responsabilidade | Ponto de entrada |
|---|---|---|
| **Bootstrap** | Diagnosticar, consultar, configurar ou revisar uma instância FES | [Skill](https://github.com/sergiocardoso/fes/blob/main/.agents/skills/fes-bootstrap/SKILL.md) |
| **Doctor** | Verificar estrutura, coerência, comandos autorizados e capacidades | [Skill](https://github.com/sergiocardoso/fes/blob/main/.agents/skills/fes-doctor/SKILL.md) |
| **Progress** | Ler progresso declarado, dependências, atividade atual e próximo passo | [Skill](https://github.com/sergiocardoso/fes/blob/main/.agents/skills/fes-progress/SKILL.md) |
| **Return** | Produzir um retorno estruturado ao humano ou orquestrador | [Skill](https://github.com/sergiocardoso/fes/blob/main/.agents/skills/fes-return/SKILL.md) |

Cada componente combina um `SKILL.md` voltado ao agente com uma implementação determinística em Python. Consulte a [referência de arquitetura](docs/architecture.md) (em inglês).

### 1. FES Bootstrap — adoção como consultoria

Bootstrap não é um instalador cego de templates. Ele começa por fatos observáveis e utiliza uma conversa conduzida pelo agente para decidir o que o projeto precisa.

| Modo | Quando utilizar | Comportamento |
|---|---|---|
| **NEW** | Um novo projeto Git | Criar os artefatos FES ausentes e aprovados |
| **ADOPT** | Um projeto existente | Inventariar e preservar arquivos existentes; reaproveitar mecanismos reconhecidos; propor migração sem executá-la |
| **REVIEW** | Um projeto já configurado | Inspecionar artefatos, verificações e lacunas atuais sem regravar o alvo |

```mermaid
flowchart LR
    B0[Identificar] --> B1[Diagnosticar]
    B1 --> B2[Consultar]
    B2 --> B3[Apresentar e aprovar]
    B3 --> B4[Aplicar]
    B4 --> B5[Verificar]
    B5 --> B6[Registrar]
```

Durante a consultoria, o agente pergunta apenas o que não consegue descobrir, aceita “não sei”, explica alternativas e contrapartidas e registra a decisão do responsável. Escolhas críticas sobre memória privada e fontes externas exigem aceite explícito. O preview vincula as operações aprovadas ao alvo e aos hashes dos conteúdos; a aplicação recusa divergências. Um preview não comprova, por si só, que uma pessoa realmente autorizou o plano.

O módulo Memory Engineering considera seis capacidades: destino das decisões, recuperação de contexto na entrada, continuidade, coerência, governança das fontes e validade. A verificação inicial registra o que foi conferido e o que não pôde ser demonstrado.

### 2. FES Doctor — evidência, não confiança

Doctor produz JSON estruturado ou um relatório Markdown derivado. Ele distingue o que foi verificado, o que falhou e o que não foi executado.

| Nível | Padrão | Finalidade |
|---|---|---|
| **L1 — Estrutura** | Ativo | Conferir os artefatos obrigatórios do projeto. |
| **L2 — Coerência** | Ativo | Validar metadados, IDs, status, relações, links e contenção de caminhos. |
| **L3 — Comandos** | Inativo | Executar comandos de teste e lint declarados pelo projeto, mediante autorização explícita. |
| **L4 — Capacidades** | Inativo | Comparar capacidades declaradas com a verificação atual de um alvo configurado pelo Bootstrap. |

O L3 apresenta primeiro a lista exata de comandos e uma impressão digital vinculada ao alvo resolvido. A execução autorizada confere a impressão e usa a mesma lista em memória para validação e execução. Isso reduz divergências entre o autorizado e o executado, mas **não é sandbox nem sistema de autenticação**.

O L4 trata evidência inexistente, declaração inválida, afirmação refutada e estado declarado acima do comprovado como erros. Um estado comprovado superior gera aviso de declaração desatualizada. Evidência histórica não é automaticamente prova de que uma capacidade continua funcionando hoje.

### 3. FES Progress — continuidade sem reconstruir tudo

Progress lê a hierarquia declarada de missões, incrementos, tarefas e subtarefas em `PROJECT_STATE.md`, junto às informações locais do Git. Possui visões de resumo, detalhe e foco.

É intencionalmente somente leitura. Não inventa estados de tarefas nem comprova que toda atividade declarada aconteceu. Torna visível o estado registrado, incluindo aprovações, bloqueios e dependências.

### 4. FES Return — transferência explícita de contexto

Return consolida uma missão em um artefato Markdown estruturado: objetivo, entregas, decisões, testes, evidências, limitações, próximo passo e estado Git.

O retorno mais recente é gravado localmente em `.fes/return/latest.md`; evidências duráveis pertencem aos registros versionados do projeto. Padrões conhecidos de segredos são recusados, mas isso não substitui a revisão de conteúdo sensível.

Um humano ou orquestrador pode utilizar esse artefato para retomar uma missão em nova sessão sem depender exclusivamente da conversa anterior.

## Maturidade de capacidades: declarado versus comprovado

Uma distinção importante no FES é a diferença entre um mecanismo que existe, outro que o agente consegue acessar e um terceiro cuja eficácia foi efetivamente demonstrada.

```mermaid
flowchart LR
    A[Ausente] --> B[Proposta] --> C[Instalada] --> D[Configurada]
    D --> E[Acessível ao agente] --> F[Operacional comprovada] --> G[Eficácia avaliada]
```

O **estado declarado** é o que o perfil afirma. O **estado comprovado** é o estado mais alto sustentado por evidência validada e aplicável. A **verificação atual** registra as verificações tentadas agora. Uma verificação não executada não é uma falha, mas não pode elevar o estado comprovado.

A escada é deliberadamente conservadora: um arquivo gerado não é um comportamento demonstrado, testes aprovados não equivalem a uma transferência bem-sucedida entre agentes, e um mecanismo operacional não comprova eficácia mensurável.

## Primeiros passos

### Requisitos

- Python 3.14 e Git.
- Uma versão recente do pip com suporte a grupos de dependências (`--group`).
- PyYAML para Doctor; pytest e Ruff para as verificações de desenvolvimento.
- Um agente de codificação para a consultoria interativa do Bootstrap. Os exemplos usam Bash e repositórios Git descartáveis.

### Instalação e execução dos exemplos

```bash
# Clone a distribuição do FES
git clone https://github.com/sergiocardoso/fes.git
cd fes

python3.14 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install --group dev

# Execute a suíte de testes
.venv/bin/pytest

# Exercite os quatro componentes em repositórios descartáveis
bash examples/quickstart.sh
```

O fluxo de exemplo exercita NEW, ADOPT, REVIEW, Doctor, Progress e Return. É uma demonstração determinística, não um substituto da consultoria humana ou das avaliações em novas sessões.

### Aplicar o FES a um projeto real

Inicie uma sessão do agente de codificação com acesso ao checkout do FES e ao repositório alvo. Forneça a instrução abaixo, adaptando os dois caminhos:

```text
Leia <checkout-fes>/.agents/skills/fes-bootstrap/SKILL.md.
Aplique o fluxo FES Bootstrap ao <repositorio-alvo>.
Comece por um diagnóstico somente leitura. Apresente fatos, modo e lacunas.
Pergunte apenas o que não puder ser respondido pelo projeto.
Não grave arquivos antes de eu aprovar explicitamente o preview do plano.
Registre os resultados da verificação, inclusive o que não foi executado.
```

Um projeto que já possui instruções ou decisões deve ser diagnosticado em vez de forçado ao modo NEW. ADOPT preserva os artefatos existentes; REVIEW destina-se a um alvo configurado. Veja o [guia passo a passo](docs/quickstart.md) para a sequência completa de comandos.

### Inspecionar diretamente um projeto

A partir do checkout do FES, substitua o caminho absoluto do alvo:

```bash
TARGET=/caminho/do/projeto
PY=.venv/bin/python

# Identificar o modo de adoção e inspecionar fatos
$PY .agents/skills/fes-bootstrap/fes_bootstrap.py diagnose "$TARGET"

# Estrutura e coerência; sem execução de comandos por padrão
$PY .agents/skills/fes-doctor/doctor.py "$TARGET"

# Capacidades atuais de um alvo configurado pelo Bootstrap (experimental)
$PY .agents/skills/fes-doctor/doctor.py "$TARGET" --capabilities

# Recuperar a atividade atual declarada e o próximo passo
$PY .agents/skills/fes-progress/fes_progress.py "$TARGET" --view focus
```

Para o L3, revise os comandos apresentados e utilize `--commands` com a impressão correspondente apenas após aprová-los explicitamente. Não execute comandos em repositórios não confiáveis.

## Como fica um projeto com FES

Exemplo ilustrativo de uma instância NEW (os arquivos efetivos dependem do plano aprovado):

```text
meu-projeto/
├── AGENTS.md                 # Entrada canônica para humanos e agentes
├── CLAUDE.md                 # Adaptador curto e opcional de fornecedor
├── PROJECT_STATE.md          # Estado atual, andamento e próximo passo
├── docs/
│   ├── decisions/
│   │   ├── README.md         # Índice de decisões
│   │   └── DEC-0001-...md    # Decisão arquitetural versionada
│   ├── evidence/             # Plano aprovado e registros de verificação
│   └── fes-profile.md        # Perfil de capacidades declaradas/comprovadas
└── ...                       # Código existente da aplicação
```

Documentos ICE, SDD e EVAL podem ampliar o modelo de conhecimento conforme a necessidade. Eles não são todos gerados automaticamente pelo Bootstrap v0.1. Comece pelo menor conjunto de artefatos de que o projeto precisa.

## Desenvolvido com seus próprios princípios de engenharia

O FES também é um estudo de caso da abordagem que propõe. Seu primeiro ciclo foi desenvolvido em sete incrementos, com especificações, cenários de avaliação, correções orientadas por testes e revisão independente.

| Evidência do primeiro ciclo | Resultado reportado |
|---|---|
| Testes automatizados no candidato validado | 383 aprovados localmente |
| Exemplos determinísticos | NEW, ADOPT, REVIEW, Doctor, Progress e Return exercitados localmente |
| Revisão independente | Três incrementos exigiram mudanças; bloqueadores identificados foram corrigidos com testes escritos antes do código |
| Avaliação de descoberta em nova sessão (Q6) | Falhou em três execuções; resultado negativo preservado |
| Continuidade entre agentes e eficácia | Não demonstradas |

A quantidade de testes é um resultado histórico de validação local, não o status atual da CI nem uma medida da eficácia da metodologia. O [relatório anonimizado de avaliação](docs/evaluation.md) documenta escopo, falhas e limitações.

Esse é um princípio central do projeto: **um sistema de engenharia que exige evidências dos agentes precisa aplicar a mesma exigência a si próprio.**

## Escopo, limitações e direção de pesquisa

O FES chega em estágio experimental para tornar a abordagem de engenharia inspecionável e convidar contribuições com resultados reproduzíveis.

- Bootstrap NEW, ADOPT, REVIEW e Doctor L4 são experimentais. A homologação integral não foi alcançada.
- Claude Code é o agente exercitado nas avaliações conduzidas. Codex, OpenCode e outros agentes são alvos pretendidos de integração, não compatibilidades comprovadas.
- Verificações em nova sessão, segunda sessão e agente diferente (H5–H7) exigem avaliação assistida. As ferramentas atuais não demonstram essas capacidades de forma independente.
- REVIEW e L4 podem não reconciliar registros produzidos com templates anteriores; a compatibilidade entre versões de templates é uma limitação conhecida.
- ADOPT reconhece um conjunto fechado de mecanismos equivalentes; reaproveitar alternativas pode falhar nas verificações de nomes canônicos do Doctor L1.
- Python 3.14 é o runtime validado. Skills e artefatos gerados utilizam palavras-chave em português na v0.1, apesar do README bilíngue.
- Economia de tokens, velocidade de desenvolvimento, portabilidade entre agentes e melhoria de qualidade são questões de pesquisa, não resultados estabelecidos.

Avaliações futuras devem comparar a adoção em projetos reais com uma linha de base: tempo para retomar trabalho, contexto necessário, correção das decisões recuperadas, mudanças não autorizadas, retrabalho e qualidade dos retornos. Contribuições que melhorem a medição desses resultados são especialmente valiosas.

## Segurança e limites de confiança

O FES foi projetado para aprovação explícita e inspeção local de projetos, não para isolamento. Bootstrap restringe suas escritas ao alvo e recusa caminhos que escapam dele; Doctor L3 pode executar código do projeto com as permissões do usuário atual. Não utilize L3 em repositórios não confiáveis. A detecção de segredos é heurística, e evidências locais devem ser revisadas antes de compartilhamento público.

Consulte [SECURITY.md](SECURITY.md) para o modelo de segurança e o relato de vulnerabilidades.

## Documentação e contribuições

| Recurso | Conteúdo |
|---|---|
| [Arquitetura](docs/architecture.md) | Componentes, contratos e níveis de verificação |
| [Guia rápido](docs/quickstart.md) | Exemplos práticos de cada comando |
| [Avaliação](docs/evaluation.md) | Resultados, cenários que falharam e limitações conhecidas |
| [Decisões do produto](docs/decisions/DEC-0001-product-decisions-v0-1.md) | Escolhas arquiteturais centrais |
| [Contribuição](CONTRIBUTING.md) | Convenções de desenvolvimento e contribuição |
| [Changelog](CHANGELOG.md) | Alterações por versão |

Feedback, relatos de defeitos reproduzíveis e casos reais de adoção são bem-vindos. Prefira contribuições pequenas, testáveis e com evidências claras a mudanças abrangentes que aumentem a complexidade sem demonstrar valor.

## Sobre o autor

**Criado por Sérgio Cardoso — Senior Software Engineer | AI & Agentic Engineering**

O FES é um projeto independente da Flokin, construído para investigar uma questão: como tornar a engenharia de software assistida por IA mais contínua, legível, responsável e verificável à medida que os projetos crescem?

O trabalho está aberto à inspeção: as escolhas arquiteturais estão registradas nas [decisões do produto](docs/decisions/DEC-0001-product-decisions-v0-1.md), e os sete incrementos do primeiro ciclo, as revisões independentes e os resultados de testes, inclusive as falhas, estão resumidos acima e no [relatório de avaliação](docs/evaluation.md).

[Website](https://sergiocardoso.dev) · [GitHub](https://github.com/sergiocardoso) · [LinkedIn](https://www.linkedin.com/in/sergiocardososp/)

## Licença

O FES é distribuído sob a [Apache License 2.0](LICENSE). Veja [NOTICE](NOTICE) para atribuição.

<p align="center"><strong>Construa com IA. Projete para a continuidade. Verifique com evidências.</strong></p>
