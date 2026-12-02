---
name: fes-bootstrap
description: Configura o FES num projeto novo (modo NEW) ou existente (modo ADOPT, sem alterar o que existe) e revisa um já configurado (modo REVIEW, somente leitura) como consultor — diagnostica o alvo sem escrever, pergunta só o que não se descobre, aceita "não sei", recomenda com alternativas, apresenta um plano, configura só o aprovado, homologa as capacidades de Memory Engineering e registra estados com evidência. Use quando o responsável pedir para iniciar ou adotar o FES num repositório.
---

# FES Bootstrap v0 — modos NEW, ADOPT e REVIEW

Especificação: SDD-0003 (NEW), SDD-0004 (ADOPT) e SDD-0005 (REVIEW); módulo único, no
repositório do FES: `<fes>/.agents/skills/fes-bootstrap/modules/memory-engineering/MODULE.md`
(pasta `modules/` ao lado deste arquivo, não no alvo); estados: DEC-0015 e
DEC-0020.
Você conduz; o script `fes_bootstrap.py` cobre só passos determinísticos.
Rode-o com o Python do FES (com PyYAML, para o Doctor):
`<fes>/.venv/bin/python <fes>/.agents/skills/fes-bootstrap/fes_bootstrap.py`.

Princípios: consultor, não instalador de modelos; arquivo criado não é
capacidade; o responsável não precisa conhecer paradigmas; nada é escrito
no alvo antes do aceite do plano; nenhuma instalação; memória privada do
agente e escrita externa só com aceite explícito do item crítico.

## B0–B1: identificar e diagnosticar (nenhuma escrita)

1. **Identificar.** Pergunte o caminho do alvo, o propósito em uma frase
   (se não houver README que o diga) e quem trabalha nele.
2. **Diagnosticar.** `fes_bootstrap.py diagnose <alvo>`. Leia os fatos: Git,
   árvore, permissão, pontos de entrada, memória existente, referências
   externas, arquivos com provável segredo (só contagem). Se `stops` não for
   vazio, **pare** e explique (árvore suja, sem permissão, não é repositório,
   Git recusou o alvo, artefato fora do alvo). Não inspecione nada fora do
   alvo. `mode` diz `NEW`, `ADOPT` (memória ou entrada de agente existente:
   seção ADOPT abaixo) ou `REVIEW` (já configurado: seção REVIEW abaixo).
3. **Capacidades.** Apresente C1–C6 do módulo com o estado atual na escada,
   cada um citando o fato observado (em repositório vazio: `ausente`).

## B2: consultoria (nenhuma escrita)

4. **Perguntas adaptativas.** P1–P6 do módulo, uma por vez, só as não
   descobertas. P2 e P3 são críticas. Cada pergunta com recomendação segue
   este formato, sem inventar nada para preencher um campo:
   - **Fato:** o que o diagnóstico observou e que é verificável no alvo,
     com a **origem** (chave do JSON do `diagnose`, por exemplo
     `entry_points` ou `git.commits`). O que a pessoa disse na identificação
     pode complementar, nunca substituir, o fato do diagnóstico.
   - **Recomendação** e **justificativa** ligada ao fato.
   - **Alternativas** aplicáveis; se não houver, diga por quê.
   - **Custo** e **risco** da opção recomendada (não o risco de não
     decidir).
   - **Decisão do responsável:** as palavras dele, registradas como foram
     ditas.
   Se nenhum fato do diagnóstico sustenta a recomendação, diga isso em vez de
   recomendar como se houvesse.
   Segredos não são pergunta: a regra "nunca segredos" é fixa (DEC-0021);
   P5 pergunta só o que vai além de segredos e credenciais.
5. **"Não sei".** Explique em até três frases, citando o observado;
   recomende; pergunte se aceita. Aceite explícito → `recomendação aceita`
   (guarde a frase exata em `acceptance`). Resposta própria → `escolha do
   responsável`. Novo "não sei" ou silêncio → `adiada`. Item crítico nunca é
   decidido sem aceite explícito.
6. **Recomendações.** Separe sempre o que você recomenda do que será feito:
   recomendação não é operação autorizada. Adaptadores só para ferramentas
   nomeadas em P6 e verificadas (hoje: Claude Code → `CLAUDE.md`); as demais
   ficam sem adaptador, informadas.

## B3: plano e aprovação (nenhuma escrita)

7. **Plano.** Mostre, inteiro: projeto; fatos do diagnóstico; C1–C6 atual e
   alvo; respostas com origem; arquivos a criar com resumo do conteúdo (use
   `fes_bootstrap.operations` se precisar do texto exato); o que fica de fora
   (adiados); H1–H8 que rodarão e as que ficarão `não executada`; reversão.
   Antes de apresentar, rode
   `fes_bootstrap.py preview <alvo> --plan <plano.json> [--today <data>]`
   com o plano montado (sem `statement`, com `source` e `ref` da autorização):
   devolve `target` (caminho e commit do alvo) e `operations` (cada arquivo
   com SHA-256). Apresente essas operações; qualquer mudança no plano, no alvo
   ou na data depois disso exige novo `preview` e nova aprovação.
8. **Aprovação.** Peça o aceite do plano e, separadamente, de cada item
   crítico decidido. Recusa ou silêncio: pare, nada é escrito (S8). Monte o
   plano aprovado em JSON:

```json
{
  "schema": 1,
  "project": {"name": "...", "purpose": "..."},
  "answers": {
    "P1": {"origin": "recomendação aceita", "choice": "repositório", "acceptance": "aceito a recomendação",
           "consultation": {"fact": "<o que o diagnóstico observou>", "fact_source": ["memory_artifacts"],
                            "recommendation": "...", "justification": "...", "alternatives": ["..."],
                            "cost": "...", "risk": "...", "decision": "aceito a recomendação"}},
    "P2": {"origin": "adiada", "consultation": {"...": "mesmos campos; decision: \"não sei\""}},
    "P6": {"origin": "escolha do responsável", "choice": ["Claude Code"]}
  },
  "approval": {"statement": "aprovo o plano", "critical": [],
               "source": "relato do agente", "ref": "<onde a conversa está registrada>"},
  "target": {"...": "copiado da saída do preview"},
  "operations": [{"path": "AGENTS.md", "sha256": "... copiado da saída do preview"}]
}
```

`mode`: `NEW` (padrão) ou `ADOPT`, o mesmo do diagnóstico. Cada resposta
`recomendação aceita` ou `adiada` leva `consultation` com
`fact`, `fact_source` (chaves do diagnóstico; `identificação` só como
complemento), `recommendation`, `justification`, `alternatives` (ou
`alternatives_reason`), `cost`, `risk` e `decision`; o relatório de
evidências do alvo reproduz essa consultoria. Escolhas válidas e regras em
`CHOICES` e `validate_plan` do script; P1–P6 são todas obrigatórias. `source` declara de onde vem a autorização
(`persona roteirizada`, `relato do agente`, `registro do responsável`) e `ref`
aponta o registro. A frase de aceite é registrada como relato: o FES não a
comprova como autorização humana real, e o relatório diz isso. O vínculo
(`target` e `operations`) garante só que o aplicado é o apresentado; também
não comprova a aprovação humana. Plano com provável segredo é recusado sem
repetir o valor (detecção do FES Return).

## B4: configurar o autorizado

9. `fes_bootstrap.py apply <alvo> --plan <plano.json> [--today <data>]`, com a
   mesma data do `preview`. Revalida o plano e o diagnóstico, recusa outro
   destino, outro commit ou operações diferentes das apresentadas, recusa
   conteúdo com provável segredo, grava primeiro o plano aprovado em
   `docs/evidence/` e cria só arquivos inexistentes, dentro do alvo, tudo ou
   nada. Saída 1: recusa, nada mantido.

## B5: homologar capacidades reais

10. `fes_bootstrap.py verify <alvo> --agent "<ferramenta / modelo>"` roda
    H1–H4 e H8; H5–H7 saem `não executada` com motivo.
    - H5 = roteiro fixo de Q6 (EVAL-0001) em **sessão nova e independente**,
      prompt sem alteração, com gabarito preparado antes. Se não houver
      sessão independente, H5 fica `não executada`; nunca a declare aprovada.
    - H6 = segunda sessão do mesmo agente lê atual e próximo passo.
    - Resultados assistidos entram por `--assisted <arquivo.json>`:
      `[{"id": "H5", "result": "passou", "validated_by": "avaliador", "reason": "...", "ref": "..."}]`.
      Resultado `passou` ou `falhou` exige `ref` para evidência existente.
      Cada verificação automatizável tem seu validador: `doctor` (H1, H2,
      H4), `fes-progress` (H3), `fes-bootstrap` (H8); outro nome não eleva
      estado. H5 e H6 são registradas com quem as validou (`responsável`,
      `avaliador` ou `agente executor`), mas o v0 não confirma a validação
      nem a aplicabilidade: a evidência fica `existente` e não eleva o
      estado comprovado (DEC-0020).

## B6: registrar e entregar

11. `fes_bootstrap.py record <alvo> --results <resultados.json>`: calcula,
    por capacidade, declarado = comprovado (nunca acima), verificação atual e
    situação da evidência (DEC-0020); decisão adiada limita a capacidade
    a `proposta` com o marcador `adiada` (C1 depende de P1; C5 de P2, P3 e
    P5), porque conformidade de documento não comprova capacidade; cria `docs/fes-profile.md` e
    `docs/evidence/<data>-fes-bootstrap.md`; atualiza `PROJECT_STATE.md`.
    Recusa, sem gravar nada: arquivo criado pelo `apply` alterado ou trocado
    por link simbólico; resultados que não sejam exatamente H1–H8, uma vez
    cada, com estado `passou`, `falhou` ou `não executada`; resultados de
    outro alvo ou de outra configuração; resultados que divergem da
    verificação refeita na hora (as automatizáveis rodam de novo; as
    assistidas conferem a evidência); conteúdo com provável segredo. Use o
    JSON do `verify` sem editar.
12. Entregue o panorama:
    `python <fes>/.agents/skills/fes-progress/fes_progress.py <alvo> --view summary`
    e, ao orquestrador, o FES Return deste repositório.

## ADOPT: diferenças

- **B1.** Apresente `adoption`: entradas e instruções existentes, estado,
  decisões, mecanismos (estado observado e lacuna) e os arquivos preservados.
  Nenhum arquivo existente é alterado, movido ou removido.
- **B2.** Mesmas perguntas; fatos podem citar `adoption`. Considere o que os
  existentes já dizem (por exemplo, regras de memória num `CLAUDE.md`).
- **B3.** Plano com `"mode": "ADOPT"`. O `preview` traz só o que falta criar
  e a proposta de migração (`docs/evidence/<data>-fes-adopt-migracao.md`);
  o reaproveitado não é recriado. Mostre a matriz de equivalências e diga
  que a migração é proposta, não execução.
- **B5–B6.** H2–H4 e H8 saem `não executada` para o que o `apply` não criou;
  H1 falha quando há equivalentes reaproveitados (o Doctor exige os nomes do
  FES): relate, não contorne. O `record` só regrava `PROJECT_STATE.md`
  criado pelo `apply` e recusa se um arquivo preexistente mudou.
- Estado de mecanismo existente vem só da observação: configuração sem
  executável é `proposta`; nada fica acima de `instalada` sem verificação.

## REVIEW: alvo já configurado (somente leitura)

`fes_bootstrap.py review <alvo>` não escreve nada. Apresente: arquivos
criados `inalterado`, `alterado` (evolução, não falha) ou `ausente` (lacuna);
preexistentes do ADOPT; decisões adiadas; verificação atual (H3 exige só
próximo passo declarado; H5–H7 não rodam) e a comparação declarado ×
comprovado (DEC-0020); lacunas. Não corrija nem regrave o perfil: correção é
nova missão aprovada pelo responsável. Sem plano aplicado ou com registro
incoerente, diga que a comparação não foi feita e por quê.

## Paradas

| Situação | Ação |
|---|---|
| `stops` no diagnóstico | Parar e explicar; nenhuma escrita |
| Plano não aprovado | Parar em B3 |
| Item crítico sem aceite | `adiada`; nada configurado |
| Ferramenta ausente | Registrar; nunca instalar |
| `apply` ou `record` com saída 1 | Relatar; não contornar |

## Limites

- Modos NEW, ADOPT e REVIEW (somente leitura), só Memory Engineering.
- O script não conduz a conversa: perguntas, explicações e julgamento são
  seus, e são avaliados pelos cenários S1 e S9 da EVAL-0001.
- Compatibilidade de adaptadores além de Claude Code não verificada.
