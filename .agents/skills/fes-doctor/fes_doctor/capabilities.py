"""Doctor L4: capacidades de Memory Engineering em alvo configurado pelo bootstrap.

Reaproveita a verificação atual e a comparação da DEC-0020 do FES Bootstrap
(SDD-0005, D2). Só lê o alvo; H2 escreve numa cópia temporária fora dele.
"""

import importlib.util
from pathlib import Path

BOOTSTRAP = Path(__file__).resolve().parents[2] / "fes-bootstrap/fes_bootstrap.py"
PARADIGM = "Memory Engineering"
AGENT = "fes-doctor L4"
OUTCOME = {"passou": "passed", "falhou": "failed", "não executada": "not_run"}
HISTORICAL = (
    "homologação inicial registrada pelo bootstrap; aplicabilidade atual não confirmada "
    "pelo Doctor; não sustenta o comprovado"
)


def _bootstrap():
    spec = importlib.util.spec_from_file_location("fes_bootstrap_for_doctor", BOOTSTRAP)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def not_run_reason(root: Path) -> str | None:
    """Why L4 cannot run on this target, or None (D2: bootstrap targets only)."""
    has_plan = any((Path(root) / "docs/evidence").glob("*-fes-bootstrap-plano.json"))
    if not (has_plan and (Path(root) / "docs/fes-profile.md").is_file()):
        return "alvo sem plano aplicado e perfil gerados pelo bootstrap do FES; L4 não se aplica"
    return None


def evaluate(root: Path) -> tuple[list[dict], list[dict], list[dict]]:
    """Findings, capabilities (SDD-0001 schema) and criteria of L4."""
    bootstrap = _bootstrap()
    try:
        plan = bootstrap._evidence(Path(root))["plan"]
    except (bootstrap.BootstrapError, ValueError) as exc:
        finding = {
            "rule": "L4-RECORD",
            "level": "L4",
            "severity": "error",
            "file": "docs/evidence",
            "message": "Registro da aplicação do bootstrap incoerente; capacidades não comparadas",
            "evidence": str(exc),
        }
        return [finding], [], [{"id": "L4-CAPABILITIES", "verdict": "FAIL", "evidence": str(exc)}]
    results = bootstrap.verify(root, agent=AGENT, current=True)
    environment = results[0]["environment"]
    comparison = bootstrap.compare(root, results, plan)
    findings, capabilities = [], []
    for capability, item in comparison.items():
        name = f"{capability} {item['title']}"
        findings += [
            {
                "rule": f["rule"],
                "level": "L4",
                "severity": f["severity"],
                "file": "docs/fes-profile.md",
                "message": f["message"],
                "evidence": name,
            }
            for f in item["findings"]
        ]
        evidence = [
            {
                "kind": "homologação inicial",
                "ref": item["evidence_ref"],
                "status": "present" if item["evidence_exists"] else "absent",
                "validated_by": None,
                "environment": None,
                "applicable": None,
                "reason": HISTORICAL,
            }
        ]
        evidence += [
            {
                "kind": "verificação atual",
                "ref": v["check"],
                "status": "validated" if v["validated_by"] else "absent",
                "validated_by": "doctor" if v["validated_by"] else None,
                "environment": environment,
                "applicable": True if v["validated_by"] else None,
            }
            for v in item["verification"]
            if v["result"] != "não executada"
        ]
        capabilities.append(
            {
                "paradigm": PARADIGM,
                "capability": name,
                "mechanism": "repositório",
                "declared_state": item["declared"],
                "proven_state": item["proven"],
                "markers": item["markers"],
                "evidence": evidence,
                "verification": [
                    {
                        "check": v["check"],
                        "state": v["state"],
                        "result": OUTCOME[v["result"]],
                        "reason": v["reason"],
                    }
                    for v in item["verification"]
                ],
            }
        )
    errors = sum(1 for f in findings if f["severity"] == "error")
    criteria = [
        {
            "id": "L4-CAPABILITIES",
            "verdict": "FAIL" if errors else "PASS",
            "evidence": f"{len(capabilities)} capacidade(s); {errors} erro(s); H5–H7 não rodam",
        }
    ]
    return findings, capabilities, criteria
