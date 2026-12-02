from pathlib import Path

import pytest

VALID_REPO = {
    "AGENTS.md": """# AGENTS

Leia [o estado](PROJECT_STATE.md) e as [decisões](docs/decisions/README.md).
Externo: [site](https://example.com). Âncora local: [topo](#agents).
""",
    "PROJECT_STATE.md": "# Estado\n\nNada em andamento.\n",
    "docs/decisions/README.md": """# Decisões

| ID | Título | Tipo | Status |
|---|---|---|---|
| [DEC-0001](DEC-0001-primeira.md) | Primeira | architecture | superseded |
| [DEC-0002](DEC-0002-segunda.md) | Segunda | operation | accepted |
""",
    "docs/decisions/DEC-0001-primeira.md": """---
id: DEC-0001
title: Primeira
type: architecture
status: superseded
created: 2026-12-01
owners: [owner]
supersedes: []
superseded_by: DEC-0002
related_ice: [ICE-0001]
related_sdds: [SDD-0001]
related_issues: [X-1]
related_prs: []
sources:
  - https://example.com/a
  - docs/ice/ICE-0001-investigacao.md#contexto
---

# DEC-0001 — Primeira

Ver [SDD-0001](../sdd/SDD-0001-desenho.md#objetivo) e ICE-0001. Substituída por DEC-0002.
""",
    "docs/decisions/DEC-0002-segunda.md": """---
id: DEC-0002
title: Segunda
type: operation
status: accepted
created: 2026-12-01
owners: [owner]
supersedes: [DEC-0001]
superseded_by: null
related_ice: []
related_sdds: []
related_issues: []
related_prs: []
related_evals: [EVAL-0001]
sources:
  - docs/decisions/DEC-0001-primeira.md
---

# DEC-0002 — Segunda

Substitui DEC-0001. Avaliada em EVAL-0001.

```txt
DEC-0099 em bloco de código não conta
[link](nao-existe.md)
```

Código inline `[x](inexistente.md)` não é link.
""",
    "docs/ice/ICE-0001-investigacao.md": """---
id: ICE-0001
title: Investigação
type: investigation
status: active
created: 2026-12-01
owners: [owner]
related_decisions: [DEC-0001, DEC-0002]
related_sdds: [SDD-0001]
related_issues: []
sources: []
---

# ICE-0001 — Investigação

## Contexto

Decidido em DEC-0001 e DEC-0002.
""",
    "docs/sdd/SDD-0001-desenho.md": """---
id: SDD-0001
title: Desenho
status: accepted
created: 2026-12-01
owners: [owner]
related_ice: [ICE-0001]
related_decisions: [DEC-0001]
related_issues: []
components: [doctor]
sources: []
---

# SDD-0001 — Desenho

## Objetivo

## Objetivo

Segunda seção homônima: [ver](#objetivo-1).
""",
    "docs/evals/EVAL-0001-avaliacao.md": """---
id: EVAL-0001
title: Avaliação
type: evaluation
status: proposed
created: 2026-12-01
owners: [owner]
target: doctor
related_sdds: [SDD-0001]
related_decisions: []
sources: []
---

# EVAL-0001 — Avaliação
""",
}


def write_repo(root: Path, files: dict[str, str]) -> Path:
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


def edit(root: Path, rel: str, old: str, new: str) -> None:
    path = root / rel
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{old!r} ausente de {rel}"
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return write_repo(tmp_path / "repo", VALID_REPO)
