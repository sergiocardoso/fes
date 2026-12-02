---
name: fes-progress
description: Mostra onde o projeto está (missões, incrementos, tarefas e subtarefas, com estados, fases, dependências, atividade atual e próximo passo) a partir da seção Andamento do PROJECT_STATE.md, e orienta quando o agente deve atualizá-la. Use ao começar ou retomar uma missão, ao mudar o estado de uma atividade e ao preparar um retorno ao orquestrador.
---

# FES Progress v0

Contrato normativo: SDD-0001, seção FES Progress. Requer Python 3.14, somente
biblioteca padrão. Somente leitura: o script não altera estados, não corrige
documentos e não infere nada.

## Ver o panorama (agente)

```sh
python .agents/skills/fes-progress/fes_progress.py . --view summary   # resumo
python .agents/skills/fes-progress/fes_progress.py . --view detail    # árvore completa
python .agents/skills/fes-progress/fes_progress.py . --view focus     # ramo atual
python .agents/skills/fes-progress/fes_progress.py . --view summary --markdown
```

- Cores: `--color auto` (padrão; desligadas com `NO_COLOR` ou fora de
  terminal), `always` ou `never`.
- Saída 0: panorama, com avisos. Saída 1: seção ausente, inválida ou
  contraditória; só os erros, com linha e motivo. Saída 2: falha de leitura ou
  do script.
- Git recusado (`dubious ownership`): branch e HEAD saem desconhecidos; o
  script não contorna `safe.directory`. A exceção por comando é a do
  `AGENTS.md` do projeto, quando houver.
- Quem executa é o usuário do agente. O responsável não executa código do
  repositório; recebe o panorama na resposta do agente ou no FES Return. No
  Claude Code, `!` seguido do comando roda na sessão do agente.

## Formato da seção `## Andamento`

```text
- FES-001 Missão · em andamento · ref: ICE-0001
  - I3 Incremento · em andamento
    - I3.1 Tarefa · concluído · fase: implementação · ref: 87300e6
    - I3.2 Tarefa · aguardando aprovação · fase: homologação · depende: I3.1 · atual
      - I3.2.1 Subtarefa · pendente
```

- Níveis por 2 espaços: missão, incremento, tarefa, subtarefa.
- Estados: `pendente`, `em andamento`, `aguardando aprovação`, `bloqueado`,
  `concluído`.
- Fases (opcional, tipo de trabalho): `implementação`, `homologação`,
  `revisão`, `publicação`, `integração`. Estado não é fase.
- Campos opcionais: `fase`, `depende` (IDs separados por vírgula), `motivo`,
  `ref` (evidência, commit, PR, documento) e o marcador `atual`.
- IDs estáveis: tarefa `<incremento>.<n>`, subtarefa `<tarefa>.<n>`; nunca
  renumerar nem reutilizar.
- Incremento encerrado fica numa linha com `ref` para a evidência; só
  pendências abertas continuam como filhos.

## Quando atualizar (agente)

Atualize a seção na mesma gravação do `PROJECT_STATE.md`, e rode o script em
seguida; erro na saída 1 se corrige antes de seguir.

| Momento | Atualização |
|---|---|
| Início da missão | Missão `em andamento`; incrementos planejados `pendente`, com `depende` só quando declarado |
| Início de uma atividade | Item `em andamento`, `· atual` movido para ele; pais `pendente` passam a `em andamento` |
| Conclusão de uma atividade | `concluído` com `ref` para a evidência; `atual` movido para a próxima atividade ativa ou removido |
| Bloqueio identificado | `bloqueado` com `motivo` ou `depende` |
| Pedido de aprovação | `aguardando aprovação`, em geral com `atual` |
| Encerramento da missão | Missão `concluído`; incrementos em uma linha; pendências abertas permanecem visíveis |

Regras:

- Atualize só com fatos e evidências: comando executado, artefato produzido,
  decisão registrada. Relato do responsável vale como relato, com `ref` para
  onde foi registrado.
- Implementação concluída não implica homologação, publicação nem integração
  concluídas; cada uma é item próprio, com a fase correspondente.
- Nunca marque `concluído` o que só foi proposto, nem `integração` sem o merge
  observado no Git local.
- Dependência só quando existe de fato; a ordem da lista não é dependência.

## Com o FES Return

Inclua a saída de `--view summary --markdown` em `## Próximo passo` do
retorno. Os dois leem o mesmo `PROJECT_STATE.md`.

## Limites

- Reflete o que está declarado; não confere `ref` nem estados contra o Git.
- Símbolos Unicode; sem modo ASCII.
