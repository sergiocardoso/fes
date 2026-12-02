<p align="center"><img src="assets/fes.png" alt="FES — Flokin Engineering System" width="180"></p>

# FES — Flokin Engineering System

**Memória e continuidade de projetos conduzidos por agentes, baseadas em evidência.**

[English](README.md)

> **Estado: `v0.1.0-alpha`.** FES Doctor, FES Progress e FES Return estão
> integrados e testados. O Bootstrap (NEW, ADOPT, REVIEW) e o Doctor L4 são
> **experimentais**: a homologação integral não foi alcançada. Veja o
> [resumo das avaliações](docs/evaluation.md) (em inglês), inclusive os
> resultados negativos.

## Por quê

Agentes esquecem. Sessões terminam, ferramentas mudam, e decisões espalhadas
em conversas e memórias privadas se perdem. O FES guarda a memória do projeto
no repositório, onde qualquer agente ou pessoa a recupera, e declara cada
capacidade só até onde a evidência comprova.

## O que você recebe

| Componente | Função |
|---|---|
| **FES Bootstrap** | Configura o FES como consultor: **NEW** (repositório novo), **ADOPT** (projeto existente, sem alterar seus arquivos), **REVIEW** (já configurado, somente leitura) |
| **FES Doctor** | Diagnostica uma instância FES: estrutura e coerência por padrão; comandos declarados (L3) e capacidades (L4) só com autorização explícita |
| **FES Progress** | Panorama somente leitura do `PROJECT_STATE.md` e do Git local |
| **FES Return** | Um retorno estruturado ao orquestrador, bloqueando prováveis segredos |

Cada componente é uma skill em `.agents/skills/`: um `SKILL.md` que o agente
segue e um script determinístico. Detalhes em
[docs/architecture.md](docs/architecture.md) (em inglês).

## Requisitos

Python 3.14 e Git. Dependência de execução: PyYAML (FES Doctor).

## Instalação

```sh
git clone <url-do-repositório> fes && cd fes
python3 -m venv .venv && .venv/bin/pip install --group dev
.venv/bin/pytest
```

## Guia rápido

Todos os exemplos, em repositórios descartáveis:

```sh
bash examples/quickstart.sh
```

Passo a passo de cada comando em [docs/quickstart.md](docs/quickstart.md).
No uso real, peça ao seu agente que siga
`.agents/skills/fes-bootstrap/SKILL.md` no seu repositório: ele diagnostica
primeiro, pergunta só o que não descobre e não escreve nada antes da sua
aprovação do plano.

## Limitações

- As instruções das skills e os artefatos gerados estão em português na v0.1.
- Só um agente (Claude Code) foi exercitado; outros são pretendidos, não
  verificados.
- Partes experimentais e lacunas: [docs/evaluation.md](docs/evaluation.md#limitations).

## Contribuição e segurança

[CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) ·
[CHANGELOG.md](CHANGELOG.md)

## Licença e autoria

Apache License 2.0 — veja [LICENSE](LICENSE) e [NOTICE](NOTICE).
Criado por **Sérgio Cardoso** — <https://sergiocardoso.dev>.
