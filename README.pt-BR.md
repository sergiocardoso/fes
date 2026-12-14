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

<p align="center"><a href="README.md">English</a> · <a href="FES-HANDBOOK.md">Manual FES</a> · <a href="FES-HANDBOOK.en.md">Handbook (EN)</a> · <a href="docs/quickstart.md">Guia rápido</a> · <a href="docs/architecture.md">Arquitetura</a> · <a href="docs/evaluation.md">Avaliação</a></p>

---
> **Agentes são substituíveis. O conhecimento do projeto deve permanecer.**

O FES é um sistema open source de engenharia de software orientado por evidências, para projetos conduzidos por humanos e agentes de codificação. O método também funciona sem LLM. Preserva intenção, decisões, estado e evidências versionadas, recuperáveis entre sessões, sem depender da memória privada de um agente específico.

**Versão pretendida: `v0.1.0-alpha`.** Doctor, Progress e Return estão integrados e testados no primeiro ciclo documentado. Bootstrap (NEW, ADOPT, REVIEW) e Doctor L4 continuam experimentais. A continuidade entre agentes e ganhos mensuráveis de eficiência não foram demonstrados.

## Comece aqui

| O que você deseja fazer? | Onde começar |
| --- | --- |
| Compreender e aplicar o método, mesmo sem IA | [FES Handbook](FES-HANDBOOK.md) |
| Experimentar as ferramentas ou adotar o FES | [Guia rápido](docs/quickstart.md) |
| Entender componentes e contratos | [Arquitetura](docs/architecture.md) |
| Conferir evidências, falhas e limitações | [Avaliação](docs/evaluation.md) |
| Trabalhar neste repositório | [AGENTS.md](AGENTS.md) e [PROJECT_STATE.md](PROJECT_STATE.md) |
| Contribuir ou relatar problema | [CONTRIBUTING.md](CONTRIBUTING.md) e [SECURITY.md](SECURITY.md) |

O manual em português é o percurso humano, com exemplo sem IA, catálogo de práticas, colaboração humano–IA e padrão de construção de prompts. Ele identifica propostas separadamente de capacidades implementadas. Consulte guias técnicos para comandos e contratos.

## Um pequeno ciclo — com ou sem IA

1. Leia instruções, estado atual e decisões pertinentes do projeto.
2. Estabeleça objetivo, entregável observável, limites e critérios de aceite.
3. Defina o comportamento desejado e a menor execução segura, com rigor proporcional ao risco.
4. Execute manualmente ou delegue dentro das permissões e orçamento aprovados.
5. Execute os checks relevantes, confronte evidências com o aceite e obtenha aprovação humana quando exigida.
6. Registre decisões, resultados, limitações e próximo passo no repositório. Pare no gate aplicável.

Uma IA orientadora opcional auxilia na análise, no debate e na elaboração de um prompt delimitado; um agente executor pode implementar e devolver evidências. Nenhuma recomendação ou prompt concede autorização para novas frentes. O método é independente de fornecedor; a interoperabilidade real entre agentes requer avaliação.

Não é necessário aplicar todas as práticas em toda tarefa. ICE/intenção, especificação, testes e continuidade podem ser breves; EDD avalia mudanças de agentes ou processo quando pertinente. Context Engineering, Memory Engineering e Harness Engineering são complementares. O Handbook ensina a selecionar práticas e inclui exemplo reproduzível sem IA.

## Os quatro componentes

O FES combina julgamento humano ou assistido, ferramentas determinísticas Python e conhecimento versionado no repositório. Os scripts não exigem chave de API de LLM; o agente escolhido pode ter suas próprias exigências e custos.

| Ferramenta | Finalidade |
| --- | --- |
| [Bootstrap](https://github.com/sergiocardoso/fes/blob/main/.agents/skills/fes-bootstrap/SKILL.md) | Diagnosticar, consultar e propor adoção: NEW cria arquivos ausentes aprovados; ADOPT preserva arquivos existentes; REVIEW é somente leitura. Experimental. |
| [Doctor](https://github.com/sergiocardoso/fes/blob/main/.agents/skills/fes-doctor/SKILL.md) | L1 estrutura, L2 coerência, L3 comandos autorizados do projeto e L4 capacidades em instância configurada pelo Bootstrap. L4 é experimental. |
| [Progress](https://github.com/sergiocardoso/fes/blob/main/.agents/skills/fes-progress/SKILL.md) | Ler progresso declarado e próximo passo do PROJECT_STATE.md e Git local. |
| [Return](https://github.com/sergiocardoso/fes/blob/main/.agents/skills/fes-return/SKILL.md) | Gravar retorno estruturado em .fes/return/latest.md; evidência durável fica nos registros versionados. |

A instância mínima utiliza AGENTS.md, PROJECT_STATE.md e índice de decisões; outros artefatos dependem do plano aprovado. Consulte [arquitetura](docs/architecture.md) para formatos, estados, impressões digitais, autorizações e verificações.

## Experimente localmente

Ambiente validado: Python 3.14, Git, Bash e pip recente compatível com grupos de dependências.

```bash
git clone https://github.com/sergiocardoso/fes.git
cd fes
python3.14 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install --group dev
.venv/bin/pytest
bash examples/quickstart.sh
```

Os exemplos exercitam componentes em repositórios descartáveis; não demonstram continuidade entre agentes.

Para adotar o FES em um projeto real, dê ao agente acesso aos dois checkouts autorizados. Peça que leia a skill Bootstrap, diagnostique somente em leitura, realize a consultoria e mostre um preview antes de escrever. A consultoria interativa atual é conduzida por agente. Siga a [sequência de comandos da versão](docs/quickstart.md) para NEW, ADOPT e REVIEW. Aprove o preview correspondente, nunca uma configuração genérica ou um plano alterado.

## Evidências e limitações

Uma capacidade declarada não comprova operação. O FES distingue ausente, proposta, instalada, configurada, acessível ao agente, operacional comprovada e eficácia avaliada. Consulte [avaliação](docs/evaluation.md) e [arquitetura](docs/architecture.md).

- O primeiro ciclo reportou 383 testes locais aprovados no candidato validado. Evidência histórica, não estado atual da CI nem prova de eficácia do método.
- A descoberta em nova sessão (Q6) falhou três vezes; homologação integral do Bootstrap não atingida. H5–H7 não demonstram automaticamente continuidade entre agentes.
- Claude Code foi o agente exercitado na avaliação conduzida; outros agentes são alvos pretendidos, não integrações verificadas.
- REVIEW/L4 têm limitações com versões de templates; ADOPT reconhece alternativas em conjunto limitado; Doctor L1 exige nomes canônicos.
- Python 3.14 é o runtime validado; palavras-chave de skills e artefatos gerados usam português.
- Economia de tokens, produtividade, qualidade e portabilidade continuam questões de pesquisa.

## Segurança e contribuições

Use somente repositórios confiáveis e ambientes autorizados. Doctor L3 executa comandos inspecionados com as permissões do usuário atual e não é sandbox. A detecção de segredos por padrões não é garantia. Não publique credenciais, dados privados ou histórico de desenvolvimento privado. Consulte [SECURITY.md](SECURITY.md).

Contribuições, defeitos reproduzíveis e experimentos transparentes de adoção são bem-vindos. Prefira mudanças pequenas, resultados mensuráveis, evidências honestas e resultados negativos preservados. Consulte [CONTRIBUTING.md](CONTRIBUTING.md), [decisões do produto](docs/decisions/DEC-0001-product-decisions-v0-1.md) e [CHANGELOG.md](CHANGELOG.md).

## Sobre o autor

**Criado por Sérgio Cardoso — Senior Software Engineer | AI & Agentic Engineering**

O FES é um projeto independente da Flokin, construído para investigar uma questão: como tornar a engenharia de software assistida por IA mais contínua, legível, responsável e verificável à medida que os projetos crescem?

O trabalho está aberto à inspeção: as escolhas arquiteturais estão registradas nas [decisões do produto](docs/decisions/DEC-0001-product-decisions-v0-1.md), e os sete incrementos do primeiro ciclo, as revisões independentes e os resultados de testes, inclusive as falhas, estão resumidos acima e no [relatório de avaliação](docs/evaluation.md).

[Website](https://sergiocardoso.dev) · [GitHub](https://github.com/sergiocardoso) · [LinkedIn](https://www.linkedin.com/in/sergiocardososp/)

## Licença

O FES é distribuído sob a [Apache License 2.0](LICENSE). Veja [NOTICE](NOTICE) para atribuição.

<p align="center"><strong>Construa com IA. Projete para a continuidade. Verifique com evidências.</strong></p>
