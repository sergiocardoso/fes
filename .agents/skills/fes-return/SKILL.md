---
name: fes-return
description: Consolida o trabalho de uma missão ou incremento em um retorno único ao orquestrador (objetivo, entregas, decisões, testes, evidências, limitações, próximo passo e estado Git) e o grava em .fes/return/latest.md para o responsável copiar. Use ao terminar uma missão, incremento ou entrega que volta ao orquestrador.
---

# FES Return v0

Especificação: SDD-0001 (componente `fes-return`) e DEC-0019. Requer Python 3.14,
somente biblioteca padrão.

## Gerar o retorno (agente)

```sh
python .agents/skills/fes-return/fes_return.py write . \
  --mission FES-001 --increment 2 --agent "Ferramenta / modelo" <<'EOF'
## Objetivo
...
EOF
```

- Grava `.fes/return/latest.md` de forma atômica, substituindo o anterior.
  Arquivo `0640` e diretórios `2750`: só o dono e o grupo do projeto (que inclui
  o responsável) leem; outros usuários não. Diretórios existentes só são
  restringidos se isso não apagar o setgid do grupo. `.fes/` é ignorado pelo Git e pelo FES Doctor;
  evidências permanentes continuam em `docs/evidence/`.
- O cabeçalho (projeto, caminho, missão, incremento, data, agente, ID do
  retorno), a seção `## Estado Git` e a marca final são gerados pelo script.
- Saída 0: gravado, com bytes e SHA-256. Saída 1: corpo inválido ou provável
  segredo; nada é gravado. Saída 2: caminho do retorno sai do projeto ou falha
  de escrita.
- O script nunca copia para a área de transferência.

## Corpo do retorno

Seções obrigatórias, nível 2, nesta ordem: `## Objetivo`, `## Entregas`,
`## Decisões`, `## Testes`, `## Evidências`, `## Limitações`,
`## Próximo passo`. Sem título de nível 1 e sem `## Estado Git`.

`## Testes` contém uma tabela com a coluna `Situação`, cada linha com
`verificado` (executado e observado nesta missão), `reportado` (afirmado por
outra pessoa ou agente, não reexecutado) ou `não executado`.

Regras:

- Consolide a missão inteira, não a última resposta: releia a conversa e os
  artefatos (`PROJECT_STATE.md`, evidências, ICE) antes de escrever.
- Preserve erros, ressalvas, bloqueios e resultados negativos em
  `## Limitações`; nunca os omita para encurtar.
- Cite caminhos em código (`docs/evidence/x.md`), não como links.
- Nunca inclua credenciais, tokens ou segredos. O script recusa padrões
  conhecidos, mas a responsabilidade é de quem escreve.
- Estado Git vem de referências locais; não afirme o que existe no remoto.

## Copiar (responsável, no próprio shell)

O responsável não executa código do repositório. Revise a função abaixo uma
vez e copie-a para a sua própria configuração de shell (por exemplo,
`~/.zshrc`); nunca a carregue a partir deste arquivo. Ela só usa ferramentas do
sistema, lê o retorno como dado e recusa arquivos que resolvam para fora do
projeto, conferindo o arquivo efetivamente aberto.

```sh
fes_copy_return() {
  local root file opened tmp tool outcome
  root="$(realpath -e .)" || { echo "CÓPIA NÃO REALIZADA: diretório atual inválido"; return 1; }
  file="$root/.fes/return/latest.md"
  if [ ! -f "$file" ]; then
    echo "CÓPIA NÃO REALIZADA: retorno ausente em $file"
    return 1
  fi
  tmp="$(mktemp)" || { echo "CÓPIA NÃO REALIZADA: mktemp falhou"; return 1; }
  outcome=abertura
  {
    opened="$(readlink "/proc/$$/fd/3")"
    if [ "$opened" != "$file" ] || [ ! -f "$opened" ]; then
      outcome=fora
    elif cat <&3 >"$tmp"; then
      outcome=ok
    else
      outcome=leitura
    fi
  } 3<"$file" 2>/dev/null
  case "$outcome" in
    ok) ;;
    fora) echo "CÓPIA NÃO REALIZADA: o retorno resolve para fora do projeto: $opened" ;;
    leitura) echo "CÓPIA NÃO REALIZADA: falha ao ler o retorno" ;;
    *) echo "CÓPIA NÃO REALIZADA: não foi possível abrir $file" ;;
  esac
  if [ "$outcome" != ok ]; then
    rm -f "$tmp"
    return 1
  fi
  if [ -n "$WAYLAND_DISPLAY" ] && wl-copy --type text/plain <"$tmp"; then
    tool=wl-copy
  elif [ -n "$DISPLAY" ] && xclip -selection clipboard -in <"$tmp"; then
    tool=xclip
  else
    rm -f "$tmp"
    echo "CÓPIA NÃO REALIZADA: nenhum mecanismo de área de transferência funcionou"
    return 1
  fi
  echo "Copiado via $tool: $(wc -c <"$tmp" | tr -d ' ') bytes, SHA-256 $(sha256sum <"$tmp" | cut -d' ' -f1)"
  rm -f "$tmp"
}

```

Uso: na raiz do projeto, `fes_copy_return`. Para conferir que a área de
transferência contém o retorno inteiro: `wl-paste --no-newline | sha256sum`
deve repetir o SHA-256 informado. Depois de colar, a última linha deve ser
`— Fim do retorno <ID> —`, com o mesmo ID do cabeçalho.

## Limites

- Detecção de segredos por padrões conhecidos; não substitui revisão.
- Cópia exige sessão gráfica do responsável (Wayland ou X11); sem ela, a
  função informa que a cópia não aconteceu.
- `/proc` é necessário para conferir o arquivo aberto (Linux).
