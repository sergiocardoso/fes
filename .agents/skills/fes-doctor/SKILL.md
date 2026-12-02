---
name: fes-doctor
description: Diagnóstico de uma instância FES nos níveis L1 (artefatos mínimos) e L2 (metadados, IDs, status, relações e links), sempre; L3 (comandos declarados) e L4 (capacidades) só com autorização. Use antes de commit ou ao revisar um projeto FES.
---

# FES Doctor

Especificação: SDD-0001, seções "FES Doctor", "Resultado do Doctor" e
"Metadados e relações"; L3 e L4 no SDD-0005. Requer Python 3.14 e PyYAML 6.

## Executar

```sh
python .agents/skills/fes-doctor/doctor.py [repositório] [--format markdown|json] [--out DIR]
    [--commands IMPRESSAO] [--capabilities]
```

- Sem `--out`: imprime o relatório (Markdown, padrão) ou o resultado JSON e
  não grava nada.
- Com `--out DIR`: grava `fes-doctor-result.json` (fonte única) e
  `fes-doctor-report.md` (derivado do JSON).
- Código de saída: 0 sem erro; 1 com ao menos um erro; 2 falha do Doctor ou
  alvo inválido.

## O que verifica

| Regra | Verificação |
|---|---|
| L1-REQUIRED | `AGENTS.md`, `PROJECT_STATE.md`, `docs/decisions/README.md` |
| L2-FRONTMATTER | Cabeçalho YAML presente e válido em DEC, ICE, SDD e EVAL |
| L2-FIELDS, L2-UNKNOWN-FIELD | Campos obrigatórios; campo não previsto vira aviso |
| L2-SHAPE | Listas, `superseded_by` nulo ou ID, campos de texto |
| L2-ID | Formato, nome do arquivo, pasta e unicidade do ID |
| L2-STATUS, L2-TYPE | Status e tipo permitidos por tipo de documento |
| L2-SOURCES | Fontes locais existem, inclusive âncora |
| L2-CONTAINMENT | Arquivo lido resolve para dentro do repositório; se não, não é lido |
| L2-LINK, L2-ANCHOR | Links internos de todo `.md`, fora de código |
| L2-DEC-INDEX | Índice de decisões coerente com ID, arquivo, tipo e status |
| RL1–RL3, RL5, RL7 | Regras de relação do SDD-0001 |
| RL6 | Não automatizada: aparece como `NOT_RUN` (revisão humana) |

Sem flags, L3 e L4 aparecem como `not_run`; isso não é falha. O motivo do
L3 lista os comandos exatos que seriam executados.

| Nível | Flag | O que faz |
|---|---|---|
| L3 | `--commands IMPRESSAO` | Sem a flag, o motivo de `not_run` lista os comandos e a impressão SHA-256 do alvo e da lista exata; a execução só ocorre com essa impressão: comandos alterados depois da apresentação ou outro alvo dão `L3-AUTHORIZATION` (error), nada executado, nova autorização necessária. Executa, na raiz do alvo e sem shell, os itens `Testes` e `Lint` da seção `## Comandos` do `AGENTS.md`; recusa operadores de shell e `install` (`L3-REFUSED`); tempo limite 600 s; saída descartada; erro ou tempo esgotado: `L3-COMMAND`. Só com autorização explícita e em repositório confiável: as proteções reduzem riscos, não isolam |
| L4 | `--capabilities` | Em alvo configurado pelo FES Bootstrap: verificação atual de Memory Engineering e comparação declarado × comprovado (DEC-0020): `L4-EVIDENCE`, `L4-REFUTED`, `L4-DECLARED` (error), `L4-OUTDATED` (warning), `L4-RECORD`, `L4-PROFILE` (error: estado declarado ausente, inválido ou ilegível; nunca PASS). Nunca altera o perfil; H2 escreve só numa cópia temporária; H5–H7 não rodam |

## Limites

- Âncoras aproximam o algoritmo do GitHub; links de referência
  (`[texto][ref]`), âncoras HTML e títulos sublinhados não são verificados.
- Ignora `.git`, `.fes` (área transitória), `.venv`, `venv`, `node_modules` e caches. Não percorre
  diretórios simbólicos; links e arquivos que resolvem para fora do repositório
  não são lidos.
- `--out` só grava dentro do repositório-alvo e recusa links simbólicos para
  fora ou sobre os arquivos de saída (código 2).
- Sem rede: URLs externas não são verificadas.
- Commit e estado da árvore vêm de um `git status` somente leitura
  (`--no-optional-locks`), inclusive em worktrees adicionais. Se o Git estiver
  ausente ou recusar o repositório (por exemplo, `safe.directory`), ambos ficam
  desconhecidos; o Doctor nunca contorna essa proteção. Arquivos ignorados pelo
  Git que forem inspecionados aparecem em `ignored_inspected`, e então o
  relatório não afirma correspondência com o commit.
