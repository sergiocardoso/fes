# Flokin Engineering System — Manual de operação

**Candidato editorial 0.2 · 14/12/2026 · Português**
**Estado: candidato para revisão e adoção formal.** Não altera decisões vigentes nem constitui uma nova versão publicada do FES. O manual reúne o método já descrito pelo FES e propõe integrar práticas Flokin hoje documentadas separadamente. As propostas devem ser aceitas e versionadas antes de se tornarem normativas.

> Agentes são substituíveis. O conhecimento do projeto deve permanecer.

## Índice

1. [O que é o FES](#1-o-que-é-o-fes)
2. [Comece aqui](#2-comece-aqui)
3. [Fontes, memória e estado](#3-fontes-memória-e-estado)
4. [Ciclo de engenharia](#4-ciclo-de-engenharia)
5. [Colaboração entre humanos e IA](#5-colaboração-entre-humanos-e-ia)
6. [Padrão de prompts](#6-padrão-de-prompts)
7. [Dinâmicas e controle de direção](#7-dinâmicas-e-controle-de-direção)
8. [Ferramentas](#8-ferramentas)
9. [Exemplo integral sem IA](#9-exemplo-integral-sem-ia)
10. [Encerramento e retomada](#10-encerramento-e-retomada)
11. [Maturidade e avaliação](#11-maturidade-e-avaliação)
12. [Glossário e referências](#12-glossário-e-referências)
13. [Catálogo de práticas de engenharia](#13-catálogo-de-práticas-de-engenharia)

## 1. O que é o FES

O Flokin Engineering System (FES) é um sistema de engenharia de software orientado por intenção, contexto versionado, responsabilidade humana e evidências. Foi desenhado para projetos que usam agentes, mas seus princípios não exigem uma IA.

O problema que resolve é a perda de continuidade e de capacidade de verificação: a pessoa ou agente que chega amanhã deve conseguir saber por que uma mudança existe, o que foi decidido, o que funciona, o que falta e qual é a próxima ação segura.

O FES possui três camadas:

- **Método:** regras de trabalho, descoberta, planejamento, execução, validação e continuidade. Pode ser aplicado por uma pessoa.
- **Conhecimento:** arquivos Markdown, especificações, decisões, estado, histórico e evidências preservados no Git.
- **Ferramentas:** skills e scripts determinísticos para apoiar adoção, verificação, visualização do progresso e retornos.

O FES não é um agente de código, uma API de LLM, um serviço de memória externo ou uma garantia de qualidade automática. Nenhuma palavra-chave executa uma dinâmica por si só. Nenhum documento substitui teste, permissão ou julgamento humano.

Princípios:

1. Comece com a dor, não com uma arquitetura.
2. Prove o menor resultado útil antes de ampliar.
3. Não dependa do histórico privado de um chat.
4. Diferencie intenção aprovada de comportamento observado.
5. Use contexto relevante, não contexto máximo.
6. Decisões sensíveis exigem autorizações reais.
7. Afirmar somente o que as evidências sustentam.
8. Feche ciclos e preserve inclusive resultados negativos.

## 2. Comece aqui

Se você nunca utilizou o FES, não precisa ler todos os SDDs, instalar ferramentas ou saber o nome de todas as práticas.

### Caminho manual (sem IA)

1. Escolha um projeto e um problema delimitado.
2. Leia as regras, o estado atual e as decisões pertinentes.
3. Defina o resultado que alguém poderá observar.
4. Registre intenção, limites e critérios de aceite.
5. Execute a menor mudança suficiente.
6. Confira o resultado com testes ou observação apropriada.
7. Registre a evidência e a próxima ação.
8. Pare no fim do escopo autorizado.

Esse é o método mínimo. Quando precisar escolher uma prática de engenharia, consulte a seção 13; ela não é um checklist obrigatório de todas as metodologias. A preparação completa de uma instância FES, com metadados e verificadores, é um passo distinto.

### Caminho com agente

O humano estabelece direção e aceita o contrato. Uma IA orientadora ajuda a pensar, consultar fontes, questionar pressupostos e elaborar uma missão. Um agente executor atua sobre o repositório em escopo aprovado. A mesma pessoa ou ferramenta pode acumular papéis, mas autoavaliação não conta como revisão independente.

Para adotar as ferramentas em um projeto, leia a seção 8 e o guia rápido oficial. Não aplique configuração genérica em cima de arquivos existentes.

## 3. Fontes, memória e estado

O GitHub é a referência versionada da metodologia publicada do FES. Um checkout local representa uma versão específica, que pode conter trabalho ainda não publicado. O ambiente em execução pode estar em outra versão. Compare commit, ambiente e data antes de declarar contradições.

Em um projeto Flokin, o Notion organiza estratégia, portfólio, estudos e ligações para os repositórios. Não constitui uma cópia canônica paralela do método técnico do FES. Conversas e memória de uma IA são auxiliares, não autoridade.

| Pergunta | Onde procurar |
| --- | --- |
| Como trabalhar neste repositório? | AGENTS.md e instruções mais específicas aplicáveis |
| Onde estamos e o que vem depois? | PROJECT_STATE.md |
| Por que escolhemos determinada solução? | docs/decisions/README.md e decisões relacionadas |
| O que queremos alterar e por quê? | ICE/intent da missão |
| Qual comportamento é exigido? | SDD/spec aceita |
| Como implementar? | Plano correspondente |
| O que foi realmente verificado? | Testes executados, relatórios e evidências da versão |
| Uma capacidade funciona? | Perfil, evidência e verificação atual |
| Como passar o trabalho adiante? | Estado versionado, evidências e handoff/Return |

Leia AGENTS.md → PROJECT_STATE.md → decisões pertinentes → contrato da missão → código e evidências necessários. Não leia todo o repositório indiscriminadamente. Um humano pode seguir a mesma ordem sem qualquer agente.

Ao apurar o estado atual, confronte execução observada, código/configuração da versão e evidências aplicáveis. Ao estabelecer o estado desejado, siga a intenção e a especificação aprovadas. Uma spec não pode servir de prova de que algo já existe. Registre divergências em vez de escolher silenciosamente uma versão dos fatos.

Estrutura ilustrativa de uma instância, sujeita à versão e ao plano aprovado:

    projeto/
      AGENTS.md
      PROJECT_STATE.md
      docs/
        decisions/
          README.md
          DEC-0001-...md
        evidence/
        fes-profile.md
        ice/              # quando pertinente
        sdd/              # quando pertinente
        evals/            # quando pertinente

Reutilize documentos equivalentes em projetos existentes. A estrutura não significa que todo arquivo é obrigatório nem que Bootstrap cria todos eles. Nunca grave credenciais, dados privados ou segredos em prompts, commits e relatórios; registre somente referências seguras.

## 4. Ciclo de engenharia

| Etapa | Pergunta | Resultado necessário |
| --- | --- | --- |
| Descoberta (ICE / intenção) | Qual problema, contexto e resultado? | Contrato da missão e questões abertas |
| Especificação (SDD) | O que o sistema deve fazer? | Comportamento, limites e critérios observáveis |
| Plano | Como alterar a versão atual? | Arquivos, sequência, dependências e verificações |
| Execução | Qual a menor mudança que atende ao contrato? | Implementação e feedback, com TDD quando aplicável |
| Avaliação | O resultado corresponde ao aceite? | Testes, observação, evidências e revisão proporcional |
| Encerramento | O que permanece para a próxima sessão? | Estado, decisões, limitações e próximo passo |

No FES, ICE significa Investigação, Contexto e Escopo: o documento de descoberta que contém o contrato da missão e sua intenção. IDSD (Intent-Driven Software Development) é uma abordagem distinta, centrada na intenção, e não uma expansão da sigla ICE. A intenção é registrada no ICE, sem criar um artefato IDSD separado. ICE e intent não precisam ser documentos duplicados. SDD e plano possuem funções diferentes, mas podem compartilhar um arquivo. A intenção muda? Reavalie o contrato antes da implementação dependente. O contrato é o mesmo e apenas a técnica mudou? Atualize o plano.

### Rigor proporcional ao risco

- **Trivial:** mudança pequena, reversível e sem impacto relevante em dados, segurança ou contratos. Objetivo, limites, verificação e registro breve.
- **Normal:** alteração de comportamento ou funcionalidade controlável. ICE, spec e plano concisos, verificações e revisão cabíveis.
- **Crítico:** dados, autenticação, pagamento, disponibilidade, produção, integridade ou mudanças de difícil reversão. Contrato, contingência, revisão, evidências e gates humanos explícitos.

Não introduza documentos, dependências, agentes paralelos ou ferramentas que não resolvam uma necessidade real.

### Testes, avaliações e revisão

TDD orienta a construção por testes: falha esperada → implementação mínima → sucesso → melhoria quando necessária. EDD prepara cenários, critérios e comparação para estudar comportamento de agentes, prompts, skills ou configurações. Defina critérios antes do experimento e preserve falhas. Testes de software não demonstram automaticamente eficácia de um agente.

Escolha checks que de fato exercitem o aceite. Diferencie PASS (executado com resultado favorável), FAIL (executado e falhou), NOT_RUN (não executado) e NOT_APPLICABLE (não aplicável, com motivo). Uma verificação independente usa contexto separado e evidências, sem tratar a opinião do executor como aprovação independente. Requisitos de revisão e publicação pertencem à governança de cada projeto.

## 5. Colaboração entre humanos e IA

Esta seção consolida, como proposta de integração, as práticas de conversa e missão da Flokin. Não pressupõe uma integração automatizada.

### Papéis

| Papel | Responsabilidade |
| --- | --- |
| Responsável humano | Visão, prioridade, valor, restrições, aprovações e julgamento final |
| IA orientadora (opcional) | Entender, criticar, comparar alternativas, estabelecer contrato e preparar delegação |
| Executor (humano ou agente) | Ler regras, implementar no escopo, verificar e documentar |
| Verificador independente, quando necessário | Examinar contrato, diff e evidências em contexto separado |

### Da conversa à execução

1. Abra a conversa com uma missão, e não com uma lista de tecnologias. Informe projeto, resultado desejado e fontes autorizadas.
2. A IA deve compreender e desafiar hipóteses; perguntar somente o que falta para avançar. Não presumir acesso ao Notion, GitHub ou histórico.
3. Se houver uma decisão real e complexa, faça um Flokin Debate. Para tarefas simples, siga diretamente.
4. Converta a intenção em contrato: entregável, aceite, limites, risco, autorização e próxima ação.
5. Selecione recursos e modelo proporcionais ao trabalho. Um modelo forte pode ajudar a estruturar uma missão complexa, mas não deve ser obrigatório para cada ação. A seleção na interface depende do operador; não prometer economia ou qualidade não medidas.
6. Gere um único prompt de execução quando houver delegação. Referencie os arquivos existentes, não replique seu conteúdo.
7. O executor confirma contexto e autorização, executa, verifica e retorna evidências.
8. O orientador avalia o retorno frente ao aceite, sem reinventar o contrato. O responsável aceita, solicita correção dentro do escopo ou encerra.
9. Atualize os arquivos corretos. A próxima missão é uma decisão, não uma execução automática.

**Uma missão por conversa, não uma conversa por etapa.** Quando houver troca de modelo, perda de contexto ou nova missão independente, encerre ou prepare handoff. O resumo precisa ser legível mesmo se o chat original não estiver acessível.

## 6. Padrão de prompts

Um prompt é um contrato de delegação, não um substituto da documentação. O padrão abaixo é uma proposta de consolidação; adapte-o ao risco.

Antes de escrevê-lo, confirme:

- A intenção está clara? Há resultado observável?
- Quais fontes, versão, caminhos e decisões realmente importam?
- Quais skills, comandos e recursos existem? Quais precisariam de autorização?
- O que já está nas instruções persistentes e não deve ser repetido?
- O que não será feito? Qual é o limite de custo, tempo ou ação quando definido?
- Os critérios de aceite e verificações são concretos?
- Onde será registrado o retorno? Qual condição encerra a missão?

### Template de execução

```text
Missão: [projeto e objetivo específico]
Entregável e aceite: [resultado verificável e condições]
Contexto: [repositório, versão/ambiente conhecidos e referências relevantes]
Regras: leia AGENTS.md, PROJECT_STATE.md e os documentos pertinentes.
Recursos: [skills, ferramentas e comandos reais, se necessários]
Escopo: [mudanças autorizadas]; fora do escopo: [limites]
Verificação: [checks pertinentes e evidências esperadas]
Retorno: [entregas, decisões, resultados, limitações e próximo passo]
Pare no gate humano aplicável. Não amplie o escopo ou custos.
```

É uma estrutura adaptável: para tarefa trivial, poucas linhas bastam. Não invente nomes de arquivos, caminhos, capacidades da ferramenta ou permissões. Quando faltarem dados indispensáveis, esclareça antes de agir. Não forneça contexto secreto ou excessivo; referencie por caminho e seção. Aponte modelo sugerido somente quando houver razão (complexidade, habilidades disponíveis, orçamento); nunca afirme que o prompt controla o roteamento.

### Template de orientação

```text
Estou trabalhando no projeto [nome]. O resultado que quero é [resultado].
Consulte [fontes autorizadas] e identifique seu estado real.
Questione minha proposta, esclareça lacunas materiais e sugira a menor missão.
Se for necessário delegar, gere um prompt único, observável e proporcional.
Não inicie implementação ou custos sem a autorização aplicável.
```

Não é necessário gerar um prompt para fazer uma pergunta, tomar uma decisão humana ou executar uma ação manual. Mais prompts, documentos ou tokens não são indicadores de progresso.

## 7. Dinâmicas e controle de direção

As práticas listadas têm maturidades diferentes. Algumas estão documentadas no ecossistema Flokin, mas ainda precisam de promoção e integração formal no FES público. Não anuncie comandos como automatizados se não houver implementação e evidência.

| Dinâmica | Uso | Resultado |
| --- | --- | --- |
| Mission Protocol | Organizar uma missão (documentado na Flokin) | Contrato curto, fatia de valor, fechamento |
| Flokin Debate | Decidir entre alternativas relevantes (documentado na Flokin) | Parecer, contrapontos e decisão humana |
| Anti-Piração | Evitar desvio de escopo (princípio descrito publicamente) | Foco, ação mínima, parada |
| Flokin Pausa | Consolidar, revisar e retomar (documentado na Flokin) | Estado recuperável e próximo passo |
| Model Routing | Ajustar modelo/esforço à necessidade (orientação Flokin) | Seleção proporcional, sem garantia de economia |
| Flokin Shield | Proposta experimental de sustentabilidade | Avaliar valor, esforço e se vale continuar |
| Cognitive Persona Layer | Proposta experimental de perspectivas cognitivas | Avaliação controlada antes de adoção |

### Flokin Debate

Delimite pergunta, fatos, alternativas e limite da rodada. Convide somente perspectivas úteis (uma pessoa pode representar os contrapontos no papel). Em IA, perspectivas são simulações, não especialistas reais consultados, pesquisas de mercado ou evidência independente. Confronte premissas, custos, riscos, argumentos contrários e lacunas. Termine com recomendação provisória, menor experimento se necessário e decisão do responsável. Debate não autoriza implementação.

### Anti-Piração

A cada ação relevante, pergunte: qual a missão, o que já foi entregue, o que falta para o aceite e qual a menor próxima ação? O Mission Protocol sugere checkpoint silencioso estruturado a cada três prompts do usuário em uma missão e antecipado quando o escopo cresce ou duas investigações não avançam.

- NO RUMO: continue.
- DESVIO NÃO BLOQUEANTE: registre se útil e autorizado; volte ao objetivo.
- BLOQUEADOR REAL: apresente evidência, impacto e menor correção segura.

Não transforme checkpoints em auditorias recursivas.

### Flokin Pausa

Use ao terminar fase relevante, acumular entregas, mudar conversa principal ou perder direção. Suspenda a abertura de novas frentes e preserve o trabalho. Revise:

1. Escopo, repositório e autorizações.
2. Estado local, PRs, branches e trabalho ainda não preservado.
3. Coerência documental e fontes.
4. Saúde técnica e evidências válidas.
5. Entregas, reprovações e descobertas.
6. Economia, custo e esforço conhecidos.
7. Direção: continuar, simplificar, suspender ou mudar.
8. Contexto recuperável e apenas uma próxima missão recomendada.

A pausa não autoriza commit, push, merge, remoção, deploy, custo ou alteração de produção fora das permissões. A pausa termina quando o estado relevante está claro e o próximo passo pode ser decidido, mesmo que existam pendências não bloqueantes.

### Flokin Shield (proposta)

Uma semana de commits não prova uma semana de valor. A ideia é limitar investimento antes de obter um resultado útil demonstrável, estudar demanda antes de expandir, estabelecer orçamento com o responsável e decidir continuar, reduzir, pivotar ou parar. Não há eficácia comprovada. Não adicionar cerimônias se Anti-Piração e Pausa já atenderem.

## 8. Ferramentas

Na documentação pública consultada, v0.1.0-alpha é a versão pretendida. Doctor, Progress e Return estão integrados e testados segundo os registros publicados; Bootstrap e Doctor L4 são experimentais. O estado real de uma release deve ser conferido no repositório e na versão usados.

| Ferramenta | Finalidade | Precisa de LLM? |
| --- | --- | --- |
| FES Bootstrap | Diagnosticar, propor adoção e criar artefatos ausentes aprovados | Script não; consultoria oficial é conduzida por agente ou pode ser estudada manualmente |
| FES Doctor | Diagnosticar estrutura/coerência e, quando habilitado, comandos/capacidades | Não |
| FES Progress | Panorama somente leitura do estado registrado e Git | Não |
| FES Return | Gravar retorno Markdown estruturado | Não; o conteúdo pode ser redigido por um humano |

Bootstrap: NEW cria o que falta em novo projeto, ADOPT preserva arquivos existentes e propõe migração sem executá-la, REVIEW inspeciona alvo configurado somente em leitura. Diagnóstico → consulta → plano/preview → autorização → aplicação → verificação → registro. Preview e apply devem corresponder, inclusive na data; se houver divergência, novo preview e nova aprovação. Não invente um plano nem execute sobre projeto desconhecido.

### Instalação e inspeção

No checkout oficial da distribuição pública, siga os requisitos da versão. Os exemplos documentados usam Git, Python 3.14, pip com grupos de dependências e ambiente virtual. Apenas instale dependências após decidir que são necessárias; o método manual não depende delas. Em Bash, depois de preparar o ambiente conforme o README:

```bash
TARGET=/caminho/absoluto/do/projeto
PY=.venv/bin/python

# Diagnóstico somente leitura
"$PY" .agents/skills/fes-bootstrap/fes_bootstrap.py diagnose "$TARGET"

# Doctor padrão: L1 e L2
"$PY" .agents/skills/fes-doctor/doctor.py "$TARGET"

# Progresso declarado e próxima ação
"$PY" .agents/skills/fes-progress/fes_progress.py "$TARGET" --view focus
```

- L1: presença de estrutura. L2: metadados, estados, relações, links e contenção.
- L3: comandos de Testes/Lint do AGENTS.md, desabilitado por padrão. Inspecione os comandos e aprove a impressão digital correspondente antes de executar. Não é sandbox. Não use em repositório não confiável.
- L4: comparação de capacidades em alvo configurado por Bootstrap, experimental; não habilitar como prova universal.
- Progress não comprova as tarefas que lê.
- Return grava .fes/return/latest.md; o corpo deve conter Objetivo, Entregas, Decisões, Testes (tabela com coluna Situação), Evidências, Limitações e Próximo passo. Detecção de segredos é heurística. Registros duráveis pertencem ao repositório conforme a política, não somente ao arquivo latest.

Use o guia rápido da versão para sintaxe de preview/apply/verify/record/Return. Os comandos acima vêm da documentação pública; não foram executados para esta minuta.

## 9. Exemplo integral sem IA

O exemplo a seguir é didático, separado de qualquer projeto real. Ele mostra o método, não simula a adoção completa da instância por Bootstrap.

**Missão EX-001:** padronizar nomes de etiquetas em um utilitário Python, removendo espaços nas extremidades e convertendo para minúsculas.

**ICE:** etiquetas iguais se tornam duplicadas quando digitadas com espaços ou maiúsculas. Entregar uma função pura, sem banco de dados ou serviço externo. Risco trivial no exemplo isolado.

**SDD/aceite:** entradas string. "  Azul " retorna "azul"; "VERDE" retorna "verde"; string só de espaços retorna string vazia. Não tratar dados persistidos, emojis de domínio, validação de tipo, duplicação no banco ou interface.

**Plano:** criar um diretório descartável, escrever teste antes da função, executar o teste para observar falha esperada, implementar a função e reexecutar. Não instalar dependências.

Crie manualmente test_tags.py:

```python
import unittest
from tags import normalize

class TagsTest(unittest.TestCase):
    def test_trim_and_lower(self):
        self.assertEqual(normalize("  Azul "), "azul")

    def test_uppercase(self):
        self.assertEqual(normalize("VERDE"), "verde")

    def test_blank(self):
        self.assertEqual(normalize("   "), "")

if __name__ == "__main__":
    unittest.main()
```

Execute python3 -m unittest -v. Antes de criar tags.py, o import falha; isso demonstra a ausência do módulo, não a correção do comportamento. Agora crie tags.py:

```python
def normalize(value: str) -> str:
    return value.strip().lower()
```

Reexecute python3 -m unittest -v e observe se os três testes passam. Se falhar, corrija e reexecute. Confira os arquivos que mudou. O teste é limitado aos três critérios acima; não prova a segurança de uma aplicação real.

Registre o resultado no estado e na evidência da missão, com a versão do Python, comando, resultado observado e data. Exemplo de campos, **a preencher com a execução real**:

```markdown
# EX-001 — normalização de etiquetas
- Estado: [concluído/em validação/etc.]
- Objetivo: normalizar string de etiqueta.
- Aceite: [resultado observado de cada caso].
- Evidência: [comando, ambiente, saída efetiva].
- Fora do escopo: armazenamento e interface.
- Próximo passo: aguardar decisão sobre integração; não iniciar automaticamente.
```

**Verificação desta minuta:** em 14/12/2026, os dois blocos Python acima foram extraídos e executados em um diretório temporário com Python 3.12.16, via unittest. Antes da implementação: falha de importação esperada (saída 1). Após a implementação: três testes passaram (saída 0). Isso valida somente o exemplo didático; não valida a instalação do FES, os seus scripts nem a eficácia do manual para terceiros.

Pronto. A pessoa fez uma missão completa sem enviar um prompt, ativar uma skill, contratar uma IA ou acessar um serviço de LLM. Se delegar o mesmo trabalho, use o template da seção 6 e as mesmas condições de aceite.

## 10. Encerramento e retomada

Definition of Done: implementado no escopo + verificado com evidência apropriada + continuidade registrada. Distinguir implementado, verificado, PR aberto, mergeado, publicado, validado em produção e validado comercialmente.

Antes de encerrar:

- [ ] Objetivo e critérios realmente atendidos, ou estado parcial explícito.
- [ ] Arquivos e decisões identificados; conflitos registrados.
- [ ] Verificações realizadas com ambiente, versões, resultados e limites.
- [ ] Pendências e bloqueadores visíveis; sem afirmações não comprovadas.
- [ ] Conhecimento gravado em destino autorizado e sem segredos.
- [ ] Próximo passo único e gate humano identificado.

Para retomar, um humano ou agente lê AGENTS.md, PROJECT_STATE.md e a missão/decisões/evidências relacionadas. Um handoff conciso contém objetivo, entregas, fontes, limites, decisões, verificações, pendências e próxima ação. Se houver Notion, ele pode apontar para esses registros e acrescentar contexto de negócio; não exige acesso ao chat original.

A pausa, a mudança de provedor, o fim de créditos ou a ausência de um modelo não devem apagar o conhecimento. A metodologia pode continuar manualmente.

## 11. Maturidade e avaliação

Use a escada documentada de estados de capacidade: ausente → proposta → instalada → configurada → acessível ao agente → operacional comprovada → eficácia avaliada. Cada avanço requer evidência correspondente. Não confunda estado declarado, comprovado e verificação atual.

A versão pública consultada concentra o Bootstrap em Memory Engineering. O primeiro ciclo registrou testes locais e exemplos, mas a avaliação de descoberta em nova sessão não atingiu homologação integral. Continuidade entre agentes, economia mensurável e eficácia da metodologia continuam por demonstrar. Consulte o relatório da versão.

**Critérios propostos para aceitar este manual:**

- Um desenvolvedor que nunca utilizou FES lê este arquivo sem IA e explica propósito, camadas, fontes de verdade, ciclo, riscos, critérios de conclusão e mecanismos de continuidade, sem consultar conversas da Flokin.
- Ele completa o exemplo manual e distingue as verificações observadas daquilo que não foi testado.
- Uma pessoa encontra no GitHub onde adotar, verificar, contribuir e consultar limitações, sem navegar por documentos redundantes.
- Um agente de outra ferramenta, com acesso autorizado à mesma versão do projeto, recupera objetivo, decisões, estado, evidências, pendências e próximo passo sem memória da sessão anterior. Registrar tarefa, fontes, respostas e discrepâncias; não presumir que o teste passou.
- O manual distingue ferramentas existentes, práticas manuais e propostas experimentais, e não contém comandos, siglas ou links inventados. O catálogo cobre as 23 práticas do estudo prévio e as descobertas complementares sem torná-las todas obrigatórias.
- Revisão e publicação seguem a governança de desenvolvimento e distribuição; referências, exemplos e documentação em português/inglês continuam coerentes.

## 12. Glossário e referências

| Termo | Significado nesta abordagem |
| --- | --- |
| ICE | Investigação, Contexto e Escopo; documento de descoberta com a intenção da missão |
| IDSD | Intent-Driven Software Development; abordagem distinta, centrada na intenção |
| SDD | Desenvolvimento orientado por especificação de comportamento e aceite |
| TDD | Desenvolvimento orientado por testes de software |
| EDD | Desenvolvimento orientado por avaliação do comportamento de agentes |
| Context Engineering | Tornar o contexto necessário encontrável quando necessário |
| Memory Engineering | Preservar decisões, evidências e estado fora da memória transitória de um agente |
| Agent Legibility | Disponibilizar evidências do comportamento real do software, além de tornar sua estrutura legível |
| PCD | Progressive Context Disclosure: carregar primeiro a base essencial e abrir detalhes conforme a necessidade |
| ASE | Agentic Software Engineering: organizar humanos, agentes, contexto, ferramentas, controles e evidências |
| BDD | Behavior-Driven Development: cenários de comportamento observável |
| DDD | Domain-Driven Design: modelagem orientada ao domínio |
| Harness Engineering | Instruções, ferramentas, controles, permissões e feedback que envolvem o agente |
| Gate | Condição verificável ou aprovação que separa ações autorizadas de não autorizadas |
| Handoff | Transferência explícita de contexto para outra pessoa ou sessão |
| Skill | Procedimento reutilizável para orientar agente; não equivale a controle obrigatório |
| MVP | Menor produto capaz de testar valor real |

Referências públicas consultadas em 14/12/2026, na branch main:

- [FES — README em português](https://github.com/sergiocardoso/fes/blob/main/README.pt-BR.md)
- [AGENTS.md](https://github.com/sergiocardoso/fes/blob/main/AGENTS.md)
- [Guia rápido dos componentes](https://github.com/sergiocardoso/fes/blob/main/docs/quickstart.md)
- [Arquitetura](https://github.com/sergiocardoso/fes/blob/main/docs/architecture.md)
- [Avaliação](https://github.com/sergiocardoso/fes/blob/main/docs/evaluation.md)
- [Contribuição](https://github.com/sergiocardoso/fes/blob/main/CONTRIBUTING.md)
- [Segurança](https://github.com/sergiocardoso/fes/blob/main/SECURITY.md)

Para as propostas de integração, foram consultadas as práticas internas Flokin Mission Protocol v1 (27/11/2026), Flokin Debate, Flokin Pausa v1 (29/11/2026), Flokin Shield (proposta de 12/12/2026) e o Manifesto Operacional v2 (05/10/2026). Os registros privados não devem ser publicados junto ao manual. A aceitação de cada prática na metodologia pública precisa ser registrada no GitHub.

## 13. Catálogo de práticas de engenharia

Este capítulo consolida, em forma de consulta independente de IA, as 23 práticas do catálogo de estudos AI-Native da Flokin de 29/11/2026, complementadas pelas descobertas de dezembro. Não é uma lista de etapas obrigatórias. Escolha somente as práticas que resolvem a missão. O catálogo interno detalhado continua sendo material de estudo; a adoção formal e os estados técnicos do FES são definidos no GitHub.

### Como interpretar a maturidade

- **Base do método:** princípio ou procedimento descrito na documentação pública do FES; não significa uma implementação dedicada nem eficácia comprovada.
- **Apoio implementado:** existe ferramenta ou artefato correspondente nos registros públicos consultados; os limites e o grau de comprovação são os da seção 8 e da seção 11.
- **Referência complementar:** prática de engenharia útil, presente no catálogo de estudo; adoção depende do projeto. Não afirmar que há módulo FES específico.
- **Proposta experimental:** ideia ou técnica cuja integração e eficácia precisam ser verificadas antes de promoção; sem autorização automática para execução, instalação ou gasto.

Essas etiquetas editoriais agrupam a natureza das práticas e **não substituem** a escada de estados de capacidade da seção 11. Em qualquer projeto, declare separadamente o estado da capacidade, o que a demonstra, a versão e os limites. Não transforme uma descrição conceitual em status operacional.

### 13.1. Escolha rápida

| Sintoma ou necessidade | Menor combinação a considerar |
| --- | --- |
| Estamos resolvendo o problema errado | IDSD/ICE + contrato de missão |
| Requisito ou comportamento ambíguo | SDD; BDD se houver jornada |
| Bug determinístico | TDD; Agent Legibility se depender do runtime |
| Domínio complexo ou linguagem ambígua | DDD + SDD |
| Produto funciona tecnicamente mas não é bom | Agent Legibility + avaliação humana; EDD se comparar variantes |
| Agente não encontra contexto | Context Engineering + PCD + arquitetura documental |
| Erros e decisões antigas retornam | Memory Engineering + continuidade de sessões |
| Agente não consegue executar ou observar | Harness Engineering + Agent Legibility |
| Sessão cara ou longa sem avanço | Trajectory Evaluation + Anti-Piração; economia de tokens se mensurável |
| Muitas regras se contradizem | Harness Debt Management + Context Engineering |
| Risco importante de autorização ou integridade | Contenção + verificação independente |
| Mudança de modelo/skill promete melhorar resultados | EDD + baseline; Model Routing se essa for a decisão |
| Tarefas realmente independentes | Orquestração seletiva; não paralelizar por padrão |

### 13.2. Fundamentos — intenção, especificação e software

#### 01 — Agentic Software Engineering (ASE) / AI-Native Engineering

**Tipo e estado:** disciplina emergente; base conceitual do FES.

- **O que e por quê:** organizar a engenharia considerando pessoas, agentes, contexto, ferramentas, permissões e evidências como partes do mesmo sistema. Evita delegações isoladas sem continuidade ou governança.
- **Usar / evitar:** útil em projetos com trabalho assistido recorrente; não introduzir agente em uma tarefa que o humano resolve mais facilmente.
- **Manual / com IA:** no modo humano, um responsável executa o ciclo, guarda decisões e revisa entregas. Com IA, explicita papéis de orientação, execução e avaliação e delimita autoridade.
- **Verificar:** comparar entregas aceitas, tempo até aceite, retrabalho, intervenções, violações e continuidade. Volume de código não prova produtividade.

#### 02 — SDD — Spec-Driven Development

**Tipo e estado:** abordagem de desenvolvimento orientada a especificações; base do método. SDD também é usado no FES para nomear Software Design Document, um artefato. Consultar a convenção vigente.

- **O que e por quê:** transformar intenção em comportamento, contratos, invariantes e critérios de aceite verificáveis; evita implementar soluções incompatíveis.
- **Usar / evitar:** antes de alterações relevantes de comportamento, interfaces ou risco; não criar documento longo para ajuste trivial.
- **Manual / com IA:** escrever a especificação proporcional, revisar casos e limites antes de implementar. Com agente, exigir plano subordinado ao contrato aprovado, não nova interpretação silenciosa.
- **Verificar:** mapear cada requisito ao cenário/teste/evidência e registrar lacunas; aprovação da spec não significa funcionalidade entregue.

#### 03 — IDSD — Intent-Driven Software Development e ICE

**Tipo e estado:** desenvolvimento orientado à intenção (IDSD, terminologia em evolução); ICE é o documento de Investigação, Contexto e Escopo adotado pelo FES; registra a intenção, não é sinônimo de IDSD. Base do método.

- **O que e por quê:** compreender resultado, razão, contexto, expectativas, alternativas e restrições antes de escolher solução. "Quero que a retomada preserve as decisões" é intenção; instalar um banco vetorial é hipótese técnica.
- **Usar / evitar:** nova ideia, mudança de direção, pedido ambíguo; em tarefa clara, registrar só o necessário.
- **Manual / com IA:** entrevistar o responsável, anotar problema, fora de escopo e sucesso. A IA pode confrontar pressupostos com fontes e perguntar apenas o que não está esclarecido.
- **Verificar:** o responsável reconhece a intenção, os critérios respondem ao problema e alterações materiais ficam explícitas. Não duplicar ICE e intent.

#### 04 — TDD — Test-Driven Development

**Tipo e estado:** prática consolidada; base do método, com evidência de uso e testes no ciclo histórico do FES.

- **O que e por quê:** red → green → refactor. Primeiro um teste que demonstra o comportamento ainda não satisfeito; depois a mínima implementação e melhoria preservando contrato.
- **Usar / evitar:** lógica, regressões, invariantes; não forçar TDD em pesquisa aberta, revisão textual ou qualidade estética. Uma falha de infraestrutura não demonstra a propriedade desejada.
- **Manual / com IA:** escrever o teste, observar a falha esperada, implementar, repetir testes e examinar diff. Agente registra comando, versão e resultados, sem relaxar o teste para obter PASS.
- **Verificar:** falha inicial pertinente, sucesso posterior, regressões pertinentes exercitadas e critérios cobertos. A suíte só demonstra os cenários que cobre.

#### 05 — BDD — Behavior-Driven Development

**Tipo e estado:** abordagem consolidada de comportamento observável; referência complementar, não módulo FES confirmado.

- **O que e por quê:** alinhar negócio, implementação e teste com cenários em linguagem de comportamento. Dado um usuário autorizado, quando abrir a agenda vazia, então observar mensagem de ausência de eventos.
- **Usar / evitar:** jornadas, regras de negócio e estados de interface; não decupar cada detalhe interno em cenários redundantes.
- **Manual / com IA:** responsável e desenvolvedor descrevem Given/When/Then (Dado/Quando/Então). Agente deriva testes pertinentes, sem inventar requisitos ou exigir ferramenta específica.
- **Verificar:** cenário reproduzível, resultado observado e rastreável à necessidade; não confundir texto do cenário com execução.

#### 06 — DDD — Domain-Driven Design

**Tipo e estado:** abordagem consolidada de modelagem de domínio; referência complementar.

- **O que e por quê:** modelar conceitos, linguagem, regras e fronteiras do negócio de acordo com o domínio, evitando abstrações genéricas que confundem responsabilidades.
- **Usar / evitar:** domínios complexos, entidades e invariantes relevantes; um CRUD simples não precisa de arquitetura elaborada.
- **Manual / com IA:** discutir conceitos e exemplos com responsáveis, registrar linguagem e fronteiras úteis. Agente utiliza esse vocabulário e contratos para implementar; não inventa um modelo baseado apenas em nomes.
- **Verificar:** regras e exemplos validados pelo domínio, invariantes exercitadas e responsabilidades compreensíveis. Não usar quantidade de camadas como mérito.

### 13.3. Contexto, harness, competências e evidências

#### 07 — Context Engineering — Engenharia de contexto

**Tipo e estado:** disciplina; base do método, sem suíte automática completa de otimização demonstrada.

- **O que e por quê:** decidir quais regras, fatos, decisões, ferramentas e evidências estarão disponíveis agora, segundo autoridade, relevância, atualidade, completude, custo e privacidade. Contexto não é sinônimo de prompt.
- **Usar / evitar:** repositórios grandes, várias sessões, contratos conflitantes; forneça diretamente os poucos fatos em tarefa simples. Não instalar RAG ou banco vetorial por padrão.
- **Manual / com IA:** leia a missão, estado e índice; abra as fontes pertinentes, confirme versão, resolva conflitos, anote lacunas. Agente carrega contexto sob demanda, preserva regras obrigatórias e distingue instruções autorizadas de dados externos.
- **Verificar:** o executor encontra a informação correta sem inventar fatos, omitir requisito ou reler desnecessariamente. Medir erros de contexto, tempo de descoberta, tokens reais quando disponíveis. Ver também 18 e 13.6.

#### 08 — Harness Engineering — Engenharia do harness

**Tipo e estado:** disciplina; base do método, com apoio parcial de scripts e skills implementados.

- **O que e por quê:** projetar o ambiente de execução: ferramentas, entrada/saída, dependências, permissões, feedback, validação, gates e recuperação. Não é apenas prompt ou framework.
- **Usar / evitar:** comandos recorrentes, execução de testes, produção de artefatos, falhas de ferramenta ou autorização; não construir harness genérico para uma leitura simples.
- **Manual / com IA:** conferir dependências e ambiente autorizado, documentar comando real e contrato de entrada/saída, exercer sucesso/falha e registrar evidência. Agente usa ferramentas canônicas e limites reais; controles críticos dependem de permissões/CI, não apenas de texto.
- **Verificar:** comandos funcionam em ambiente identificado, falhas são visíveis, ações negadas são realmente impedidas onde o controle atua. Doctor L3 não é sandbox. Medir tempo, falhas, intervenções e recuperação.

#### 09 — Agent Skills — Competências reutilizáveis

**Tipo e estado:** padrão de empacotamento de procedimentos; apoio implementado nas skills FES, sem comprovação universal de descoberta ou obediência.

- **O que e por quê:** especificar finalidade, gatilhos, entradas, procedimento, limites, referências, retorno e verificação de uma competência reutilizável.
- **Usar / evitar:** trabalho especializado repetido, como diagnóstico de instância; não criar uma skill para cada comando ou duplicar regras globais.
- **Manual / com IA:** pessoa lê e aplica o procedimento como checklist; agente descobre pela descrição, carrega a skill pertinente e segue os arquivos canônicos. Registrar ausência de capacidade ou acesso.
- **Verificar:** seleção correta em casos positivos e negativos, saída conforme contrato, limites preservados. Use EDD para mudança comportamental; instrução não comprova enforcement.

#### 10 — EDD — Eval-Driven Development

**Tipo e estado:** avaliação orientando desenvolvimento, prática em consolidação; base do método, com avaliações históricas e resultados negativos preservados. Eficácia geral não demonstrada.

- **O que e por quê:** avaliar se uma alteração no sistema, agente, modelo, prompt, skill, memória ou harness melhora capacidades ou evita regressões. O sucesso de uma saída isolada não prova melhoria.
- **Usar / evitar:** variabilidade relevante, comparação entre variantes, troca de modelo, qualidade semântica e regressões de método; uma correção determinística pode exigir apenas TDD.
- **Manual / com IA:** definir a decisão e hipótese; congelar baseline, casos representativos e critérios antes de executar; incluir casos comuns, fronteiras e falhas anteriores; medir variantes em condições comparáveis. Humanos podem avaliar artefatos às cegas. IA julgadora é opcional, precisa de calibragem e não se autoaprova.
- **Verificar:** utilizar gates críticos, graders determinísticos, rubrica humana ou semântica, métricas de qualidade e custo. Registrar tentativas, versões, entradas, configuração, resultados positivos e negativos, incerteza e decisão. Se faltarem dados, resultado inconclusivo; uma pequena amostra não prova generalização.
- **Exemplo:** comparar duas instruções para uma tarefa de geração de roteiro em poucos casos fixos; manter critérios de utilidade, clareza, viabilidade visual, tempo e esforço. Só adotar a variante se cumprir os gates e demonstrar benefício. Não mudar critério depois de ver saídas. Sem custo adicional sem aprovação.

#### 11 — Independent Verification — Verificação independente

**Tipo e estado:** prática de qualidade; base do método, exercitada historicamente em incrementos do FES com ressalvas.

- **O que e por quê:** quem executa não é a única instância que verifica; a revisão usa contrato, diff, artefatos e evidências, evitando depender da narrativa do autor.
- **Usar / evitar:** risco relevante, decisões críticas, entrega relevante, avaliação de uma nova capacidade; revisar de forma proporcional, sem convocar vários agentes para tarefas simples.
- **Manual / com IA:** revisor independente examina a mesma versão, reproduz checks pertinentes e apresenta defeitos comprováveis. Sessão verificadora de IA separada recebe critérios e fontes, não conclusões do executor; não substituir autoridade humana.
- **Verificar:** achados com localização, severidade, evidência e impacto; registrar falsos positivos e riscos restantes. Independência de contexto não garante ausência de erros correlacionados.

#### 12 — Trajectory Evaluation — Avaliação de trajetória

**Tipo e estado:** prática emergente; referência complementar, ligada à Anti-Piração.

- **O que e por quê:** avaliar como o trabalho chegou ao resultado; uma entrega pode passar apesar de alterações indevidas, buscas repetidas, custo excessivo ou passos desnecessários.
- **Usar / evitar:** sessões longas, retrabalho recorrente, comparação de harness; não exigir telemetria detalhada para tarefa trivial ou coletar raciocínio privado.
- **Manual / com IA:** registrar eventos observáveis necessários, mudanças de escopo, comandos, erros, recuperações e evidências. Agente usa checkpoints quando duas investigações não avançam. Não criar monitoramento paralelamente à entrega.
- **Verificar:** desvios, tentativas sem avanço, tempo até resultado, verificações omitidas e intervenções. Menos passos não significa automaticamente melhor qualidade.

#### 13 — Harness Debt Management — Gestão da dívida do harness

**Tipo e estado:** prática descritiva de manutenção; referência complementar.

- **O que e por quê:** revisar regras, skills, adaptadores, gates e ferramentas que se tornaram redundantes, obsoletos ou contraditórios.
- **Usar / evitar:** instruções extensas, atualizações de ferramenta, falhas recorrentes; não remover política de segurança apenas por ausência de falha recente.
- **Manual / com IA:** inventariar somente o trecho que causa atrito; classificar manter, revisar ou candidata à remoção; vincular à falha e regra que a motivaram. Agente propõe diff e comparação, sem alterar governança aceita por conta própria.
- **Verificar:** comparar cobertura, conflitos, custo de contexto e violações antes/depois; conservar histórico e rollback. Não criar novos rituais para combater rituais.

#### 14 — Mission Contracts — Contratos de missão

**Tipo e estado:** artefato/prática; base da intenção e do escopo no FES, integrado à proposta do Mission Protocol da seção 7.

- **O que e por quê:** acordo curto que fixa objetivo, entregável observável, limites, autorização, recursos, critérios e condição de parada.
- **Usar / evitar:** trabalho que envolve decisão, execução ou delegação; uma pergunta direta não exige nova missão formal.
- **Manual / com IA:** escrever propósito, mudança permitida, fora de escopo e verificação antes de agir. Orientador prepara contrato e prompt; executor reporta a mesma missão; responsável decide alteração material.
- **Verificar:** resultado confrontado ao contrato, nenhuma mudança material não autorizada, estado real e próximo passo registrados. Desvio não bloqueante é pendência, não nova missão.

#### 15 — Agent Legibility — Observabilidade legível pelo agente

**Tipo e estado:** prática arquitetural descrita pelo FES; ferramentas específicas dependem do projeto. Não há prova universal de observabilidade.

- **O que e por quê:** tornar o comportamento real do software observável por quem o opera, humano ou agente. Código e documentos ajudam a conhecer a estrutura; execução, interface, logs, métricas e artefatos demonstram propriedades efetivas. Complementa a legibilidade do conhecimento (prática 17).
- **Usar / evitar:** UI, integração, depuração, vídeo/áudio, desempenho ou jornadas; para função pura um teste unitário pode ser suficiente. Não conceder acesso de produção apenas para obter visibilidade.
- **Manual / com IA:** escolha a propriedade a observar, ambiente autorizado e ferramenta mínima; reproduza caso, capture saída com origem/versão e compare ao aceite. Agente pode usar navegador, teste, log ou inspeção de artefato quando houver acesso comprovado; caso contrário declara limite.
- **Verificar:** evidência realmente responde ao requisito; diferenciar observado, inferido e não observado. Um MP4 decodificado prova integridade técnica limitada, não qualidade artística; screenshot isolado não demonstra toda a jornada.

#### 16 — Memory Engineering — Engenharia de memória

**Tipo e estado:** disciplina; base central e único módulo de paradigma do Bootstrap v0.1 descrito publicamente; implementado em estágio experimental, sem homologação integral nem portabilidade comprovada.

- **O que e por quê:** projetar captura, classificação, validação, consolidação, recuperação e revisão de conhecimento persistente. Acumular aprendizado válido sem perpetuar erro. Context Engineering seleciona o necessário agora; Memory Engineering governa o que permanece.
- **Usar / evitar:** múltiplas sessões, decisões, pesquisa, falhas recorrentes, retomada. Não transformar toda hipótese em norma, guardar segredos ou replicar memória não autorizada.
- **Manual / com IA:** distinguir evento observado, hipótese, proposta, decisão aceita e aprendizado evidenciado. Vincular fonte, versão, escopo, status e relação com decisão anterior; preservar resultados negativos e supersessões. Registrar no estado, decisão ou evidência responsável. Agente recupera pelas fontes canônicas, não pela memória privada.
- **Verificar:** um novo operador, sem chat anterior, localiza intenção, decisões vigentes, evidência e próximo passo sem inventar fatos. Verificar contradições, recuperação, repetição de erros e tempo. Bootstrap/Doctor dão apoio parcial; H5–H7 precisam de avaliação assistida e não demonstram continuidade entre agentes automaticamente.
- **Regra:** a verdade de runtime não é a memória. Um teste histórico não demonstra a execução atual; revise quando versão ou contrato mudar.

### 13.4. Práticas complementares e fronteiras

#### 17 — Repository Knowledge Architecture — Arquitetura de conhecimento do repositório

**Tipo e estado:** abordagem de organização; base do método, com artefatos versionados e checks estruturais do Doctor.

- **O que e por quê:** organizar documentos como mapa navegável de propósito, regras, estado, contratos, decisões e evidências, com referências e autoria.
- **Usar / evitar:** projetos longos, múltiplas pessoas/agentes; não construir grafo, índice vetorial ou árvore documental complexa se links e busca direta bastam.
- **Manual / com IA:** começar por README/AGENTS e estado; seguir IDs e links para documentos vigentes. Agente consulta somente a cadeia relevante. Grafo pode ajudar a descobrir relações, mas não é autoridade.
- **Verificar:** navegação em checkout novo, links e IDs válidos, decisão atual encontrada, material histórico identificado. Automação detecta estrutura, não verdade semântica completa.

#### 18 — Progressive Context Disclosure (PCD) — Contexto progressivo

**Tipo e estado:** padrão de carregamento progressivo; alinhado ao princípio público de descoberta progressiva, sem automação de roteamento de contexto comprovada.

- **O que e por quê:** primeiro contexto obrigatório e mapa curto; depois descrições de competências, detalhes e referências sob demanda. Evita diluir regras importantes em contexto indiscriminado.
- **Usar / evitar:** muitas skills e domínios; em projeto pequeno, ler diretamente pode ser melhor. Não resumir/ocultar requisitos críticos.
- **Manual / com IA:** leia índice e base; escolha procedimento pertinente; abra detalhes e dependências transversais conforme pergunta concreta. Agente descobre skills, regras e ferramentas por descrições reais. No fallback, consulte original.
- **Verificar:** seleção correta, requisitos obrigatórios preservados, falhas de omissão e excesso de leitura. Medir qualidade e custo junto, não somente tokens poupados.

#### 19 — Containment-First Autonomy — Autonomia por contenção

**Tipo e estado:** padrão de arquitetura e segurança; princípio alinhado a governança humana e permissões, sem alegação de módulo genérico de sandbox.

- **O que e por quê:** limitar capacidade de causar danos por ambiente, escopo e permissões para permitir autonomia segura dentro dessas fronteiras.
- **Usar / evitar:** agentes com acesso a arquivos, execução, integrações, alteração de dados; não confundir regra em Markdown, worktree ou impressão digital com isolamento de segurança.
- **Manual / com IA:** separar ambientes, usar credenciais e permissões mínimas, aprovar ações sensíveis e monitorar efeitos. Agente atua apenas no ambiente permitido, não contorna controles nem assume deploy/merge autorizado.
- **Verificar:** exercitar casos permitidos e negados em ambiente descartável autorizado; confirmar alcance real de CI, proteção de branch e controles. N/D se não observado.

#### 20 — Long-running Continuity — Continuidade de sessões

**Tipo e estado:** prática operacional; base do método, com estado, Progress e Return implementados. Independência entre agentes ainda não demonstrada.

- **O que e por quê:** preservar a missão em trocas de chat, ferramenta, operador, janela de contexto ou interrupção.
- **Usar / evitar:** ciclos relevantes, pausas, mudança de operador; não transcrever conversas inteiras nem abrir chat para cada microetapa.
- **Manual / com IA:** atualizar estado e decisões, preparar handoff com versão, aceite, evidências, limites, pendências e próximo passo. Novo operador lê a documentação, valida conflitos e respeita gate humano. Agente pode consumir FES Return quando disponível.
- **Verificar:** teste de retomada com sessão ou pessoa sem histórico, comparando as respostas à fonte congelada. Medir erros, tempo e retrabalho; não usar o próprio relato como prova independente.

#### 21 — Selective Multi-Agent Orchestration — Orquestração seletiva multiagente

**Tipo e estado:** padrão de arquitetura emergente; referência complementar, não runtime orquestrador FES comprovado.

- **O que e por quê:** dividir tarefas apenas quando houver independência, contratos de resultados e integração verificável. Especialização não implica várias entidades ativas.
- **Usar / evitar:** análises realmente independentes, revisão separada, tarefas com isolamento verificável; evitar agentes paralelos em arquivos/decisões conflitantes ou quando uma pessoa resolve melhor.
- **Manual / com IA:** distribuir trabalho com responsabilidade individual e dependências explícitas; consolidar e verificar. Agentes, se autorizados, recebem contexto mínimo pertinente, escopo de escrita não conflitante, orçamento e retorno padronizado.
- **Verificar:** qualidade integrada, conflitos, erros correlacionados, custo total e tempo até aceite comparados ao caminho simples. Não presumir independência ou aceleração.

#### 22 — AI-Assisted Formal Verification — Verificação formal assistida por IA

**Tipo e estado:** verificação matemática é disciplina conhecida; assistência por agente é emergente. Referência complementar, não capacidade FES comprovada.

- **O que e por quê:** formalizar uma propriedade e buscar prova ou verificar um modelo com ferramentas adequadas; útil quando testes por exemplos não satisfazem a garantia requerida.
- **Usar / evitar:** invariantes críticos, domínio modelável e custo justificável; não introduzir prover/model checker para mudanças comuns, nem confundir teste amplo com prova formal.
- **Manual / com IA:** humano define propriedades, hipóteses e modelo; executa verificador e revisa correspondência ao software. IA pode ajudar a formular propriedades e interpretar contraexemplos, não substitui verificador nem aprovação.
- **Verificar:** resultado da ferramenta, premissas, propriedade formalizada, limites do modelo e relação com versão real. Prova de modelo incorreto não garante produto.

#### 23 — Agent-scale Source Control — Versionamento em escala de agentes

**Tipo e estado:** prática emergente de operação; referência de pesquisa, sem gargalo de escala comprovado no FES.

- **O que e por quê:** preservar história, isolamento e integração quando várias alterações simultâneas pressionam Git, revisão e CI.
- **Usar / evitar:** somente diante de gargalos medidos de branches, filas, conflitos e integrações; Git e PRs convencionais frequentemente bastam.
- **Manual / com IA:** manter mudanças pequenas, bases claras, PRs revisáveis e worktrees quando úteis. Agentes operam dentro das permissões e nunca integram ou publicam apenas por terminar um diff.
- **Verificar:** tempo em fila, conflitos, tempo de revisão, retrabalho, integridade de histórico e checks da versão integrada. Não force push ou reduza proteção para produzir métrica melhor.

### 13.5. Ficha de adoção para um projeto

O catálogo responde o que escolher; uma ficha curta responde como a prática funciona naquele projeto real. Reutilize os arquivos e perfis já existentes. Não crie 23 documentos nem implante todas as práticas.

| Campo | Exemplo de resposta (ilustrativo) |
| --- | --- |
| Prática e necessidade | Memory Engineering: não repetir decisões já rejeitadas |
| O que e como | Registrar decisão e resultado negativo com fonte/versão |
| Onde | Índice e arquivos de decisões/evidências existentes |
| Quando | Mudança de entendimento ou encerramento relevante |
| Quem | Executor registra; responsável aprova a decisão conforme regra |
| Recuperação | Ler estado e seguir ID/link da decisão |
| Verificação | Outra sessão identifica decisão e justificativa sem chat original |
| Limites e condição de parada | Não gravar segredos nem ampliar escopo; reportar ausência de acesso |
| Estado de capacidade | Declarado/comprovado; referência da evidência e verificação atual |

Preencher esta ficha não é autorização para agir, não comprova instalação e não eleva o estado de maturidade.

### 13.6. Descobertas complementares — contexto e economia

As técnicas abaixo complementam Context Engineering, Memory Engineering e Harness Engineering. Não equivalem a novos paradigmas obrigatórios. A pesquisa FES-CONTEXT-001 de 09/12/2026 propôs comparação controlada; o registro consultado indica SPIKE não autorizado nem executado. Não há ganho econômico validado nem integração Shunt/RTK obrigatória.

| Técnica | Problema e quando escolher (ou evitar) | Aplicação manual / com IA | Como verificar / situação |
| --- | --- | --- | --- |
| Context Pollution (contaminação de contexto) | Histórico, hipóteses descartadas e instruções contraditórias diluem a missão; não tratar volume de texto como único problema. | Manual: classificar fatos, propostas, decisões e material obsoleto. IA: carregar estado vigente e fontes relevantes; descartar conteúdo não pertinente, nunca requisitos críticos. | Medir contradições, requisitos omitidos, desvios e retomada; risco a controlar, não ferramenta FES. |
| Mandatory Context (contexto obrigatório) | Regras, autorização, segurança, contratos críticos e aceite não podem ser omitidos; não transformar a base em toda a documentação. | Manual: checklist mínimo e referências originais. IA: ler antes de atuar, recuperar detalhes sob demanda; não resumir automaticamente invariantes ou limites. | Cada item essencial incluído/recuperável e corretamente aplicado, caso de omissão detectado; regra de seleção alinhada ao FES, sem módulo autônomo. |
| Prompt Engineering | Delegação ambígua; evitar prompts longos que repetem instruções persistentes. | Manual: enunciar contrato de trabalho legível. IA: seguir padrão da seção 6 e citar arquivos existentes, critérios, autorização e parada. | Menos esclarecimentos e retrabalho sem perdas de requisitos; padrão operacional proposto. |
| Context Routing / Smart Context | Excesso ou falta de contexto por domínio; evitar criar infraestrutura quando um índice basta. | Manual: regras e estado → índice → fontes pertinentes → original quando houver lacuna. IA: selecionar contextos por missão e risco, com fallback; usar somente fontes autorizadas. | Precisão da recuperação, preservação do contexto obrigatório, custo e falhas; proposta de aprimoramento do princípio PCD, não novo módulo. |
| Smart Read | Arquivos longos ou consulta dispersa; não usar recortes para ignorar contrato crítico, concorrência, segurança, migrations ou bug difícil. | Manual: busca por símbolos, seções, linhas e referências; ler arquivo integral quando necessário. IA: extração determinística, trechos com caminho/versão e fallback à origem; worker somente autorizado/necessário. | Recuperação de fatos e relações fonte/teste, rastreabilidade, nenhuma perda crítica; candidato a avaliação, não capacidade homologada. |
| Smart Output | Saída de comando volumosa; nunca esconder avisos, falhas, exit code ou evidência necessária. | Manual: inspecionar resumo e saída original quando relevante. IA: filtros explícitos preservando status, erros e recuperação de saída bruta; não repetir comando com efeitos colaterais para recuperar log. | Golden outputs, exit codes, stdout/stderr, truncamento e recuperação sem reexecução; candidato a avaliação (RTK OSS, sem instalação assumida). |
| Smart Cache | Repetição medida de extração/leitura; não usar cache como autoridade ou compartilhar dados sensíveis. | Manual: reaproveitar resultado identificado por versão/hash e revalidar quando mudar. IA: se autorizado, cache determinístico com chaves de versão, dependências, política, isolamento e invalidação. | Mostrar acerto e invalidação, ausência de dado antigo ou vazamento; proposta adiada até justificar repetição. |
| Smart Write | Reduzir duplicação ou escrita desnecessária; não delegar contratos críticos sem revisão nem escrever direto sem conferir alvo. | Manual: editar somente o necessário, reutilizar template, conferir diff. IA: referências e template primeiro; se delegar, usar alvo temporário, diff, schema, testes, gate humano. | Escopo do diff, integridade, testes e revisão; proposta adiada, escrita automática não aprovada. |
| Token Economics | Consumo crescente sem ganho de qualidade; não otimizar um contador à custa do aceite ou da segurança. | Manual: registrar tempo, esforço, custo observado e entregas aceitas. IA: medir input/output/cache/reasoning quando expostos, chamadas, retries, revisão humana e tempo até aceite; separar estimativa de consumo real. | Custo total por missão aceita (inclui tentativas e revisão; sem dividir por zero), qualidade e perdas críticas. N/D para telemetria ausente. Nenhuma economia FES comprovada. |
| Model Routing | Tarefas de complexidades diferentes requerem capacidades e orçamentos diferentes; não selecionar sempre o mais caro ou mais barato. | Manual: escolher responsável competente; ao usar IA, escolher classe/modelo proporcional. IA orientadora forte pode formular missão complexa e recomendar executor, mas a seleção efetiva pertence ao operador e à ferramenta. | Comparar qualidade, custo, latência e retrabalho sob gates equivalentes. Diretriz interna de 04/12; integração e economia não comprovadas. |
| Grill with Docs | Pressuposto, escopo ou contrato ambíguo; não conduzir interrogatório se as fontes já respondem. | Manual: confrontar hipótese com contrato, código e decisão vigente; resolver só lacunas materiais. IA: usar competência pertinente se disponível, ou fazer perguntas fundamentadas sem afirmar que uma skill foi executada. | Escopo e decisões coerentes, questões materiais resolvidas ou delimitadas, sem novas investigações recursivas; técnica complementar, não gate obrigatório. |

**Protocolo mínimo de economia proposto:** congele casos e baseline, compare ferramentas nativas com alternativas isoladas, mantenha condições equivalentes, verifique preservação de fatos e erros críticos antes de comparar tokens, custo e latência. Nunca compre créditos, instale proxy, envie código a terceiros ou altere controles sem autorização. Se não houver telemetria comparável, avaliação econômica inconclusiva.

As técnicas Smart não são cinco módulos FES implementados. Shunt e RTK são referências investigadas, não dependências aprovadas. Antes de qualquer integração, verificar licenças, versão, segurança, contrato do host, privacidade e benefício marginal. Não reaproveitar percentuais publicados por terceiros como métrica própria.

### 13.7. Dinâmicas experimentais e validação

A seção 7 explica as dinâmicas de operação já documentadas e suas condições de parada. O catálogo não cria outro ritual duplicado.

| Proposta | Manual / com IA | Critério de aprendizado / estado |
| --- | --- | --- |
| Cognitive Persona Layer (CPL) | Uma pessoa pode adotar lentes de produto, engenharia e evidência para contestar uma decisão. Com IA, experimentar critérios cognitivos operacionais explícitos em papéis existentes, sem biografias, autoridade fictícia ou obrigação de nomear personagens. Não utilizar em decisão trivial. | Comparar A: Debate original, B: lentes com referência mnemônica, C: mesmas lentes sem referência. Congelar critérios e contexto; verificador separado, falhas críticas eliminatórias, custo e qualidade registrados. FES-CPL-001 proposto em 12/12; sem aprovação de execução ou eficácia demonstrada no registro consultado. |
| Flokin Shield | Em uma revisão curta, comparar entregável perceptível, esforço, valor e feedback; decidir continuar, reduzir, pivotar ou parar. IA ajuda confrontando evidências e evitando abrir frentes. Não aplicar como ritual extra se Pausa e Anti-Piração resolvem. | Avaliar tempo até valor útil, expansão não autorizada, esforço sustentável e utilidade externa distinta de testes/commits. Proposta de piloto de 12/12, não incorporada ao núcleo como capacidade comprovada. |

### 13.8. Critério de conclusão do catálogo

O objetivo é selecionar práticas que ajudam a concluir uma missão, não maximizar quantidade de metodologias. Uma mudança normal de software pode usar ICE/SDD proporcionais, TDD e registro de continuidade, sem EDD complexo, personas, cache, grafo ou múltiplos agentes. Uma mudança de agente ou harness pode exigir EDD; uma investigação visual pode exigir Agent Legibility; uma retomada exige fontes e memória vigentes.

Para publicar o Handbook, conferir todos os 23 nomes originais, as descobertas complementares, os estados reais no GitHub, o percurso manual, a distinção entre princípios e ferramentas, e o uso de cada prática com e sem IA. Uma pessoa nova deve conseguir escolher a menor combinação adequada e explicar como verificar o resultado. A avaliação humana em novo contexto permanece pendente até ser realmente executada.

**Rastreabilidade editorial:** Catálogo de Referência 2026 (23 guias, revisão de 29/11 e ficha de 01/12), guias de Context Engineering, Harness Engineering, Agent Legibility, Memory Engineering, PCD e EDD, diretrizes FES consultadas no Notion, debates FES-CONTEXT-001 e FES-CPL-001 e documentação pública referenciada na seção 12. Os registros internos foram consultados para recuperar conceitos e propostas; a redação sintetiza seu conteúdo, não replica informações privadas nem declara integração formal. O catálogo não substitui as decisões versionadas em GitHub.

---

**Regra editorial proposta para adoção:** este manual é o candidato a ponto de entrada humano, legível offline, da versão correspondente. O README explica o produto e direciona ao manual; AGENTS.md orienta agentes e humanos dentro do repositório; a referência técnica preserva contratos e detalhes. Uma mudança que afetar o procedimento deve atualizar o manual ou declarar que o seu conteúdo segue válido. O manual não mantém uma cópia concorrente de estados voláteis, decisões ou evidências de cada projeto.
