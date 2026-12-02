import argparse
import json
import sys
from pathlib import Path

from fes_doctor.result import build_result, render_markdown

OUTPUTS = ("fes-doctor-result.json", "fes-doctor-report.md")


def _output_dir(root: Path, out: Path) -> Path | None:
    """Resolved --out inside the target repository (SDD-0001); None if it would escape."""
    real_root = root.resolve()
    directory = out.resolve()
    if not directory.is_relative_to(real_root):
        return None
    directory.mkdir(parents=True, exist_ok=True)
    if not directory.resolve().is_relative_to(real_root):
        return None
    if any((directory / name).is_symlink() for name in OUTPUTS):
        return None
    return directory


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="fes-doctor",
        description="Diagnóstico de uma instância FES: L1–L2 sempre; L3 e L4 só com autorização.",
    )
    parser.add_argument("root", nargs="?", default=".", help="repositório avaliado (padrão: .)")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument(
        "--out",
        type=Path,
        help="grava fes-doctor-result.json e fes-doctor-report.md neste diretório",
    )
    parser.add_argument(
        "--commands",
        metavar="IMPRESSAO",
        help="L3: executa os comandos de teste e lint declarados, só com a impressão de "
        "autorização apresentada para este alvo e estes comandos (repositório confiável)",
    )
    parser.add_argument(
        "--capabilities",
        action="store_true",
        help="L4: verificação atual das capacidades de alvo configurado pelo FES Bootstrap",
    )
    args = parser.parse_args(argv)
    root = Path(args.root)
    if not root.is_dir():
        print(f"fes-doctor: alvo não é um diretório: {root}", file=sys.stderr)
        return 2
    out = None
    if args.out:
        try:
            out = _output_dir(root, args.out)
        except OSError as exc:
            print(f"fes-doctor: não foi possível preparar --out: {exc}", file=sys.stderr)
            return 2
        if out is None:
            print(
                f"fes-doctor: --out deve ficar dentro do repositório-alvo, sem links simbólicos "
                f"para fora nem sobre os arquivos de saída: {args.out}",
                file=sys.stderr,
            )
            return 2
    try:
        result = build_result(root, commands=args.commands, capabilities=args.capabilities)
        as_json = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        report = render_markdown(result)
        if out:
            (out / OUTPUTS[0]).write_text(as_json, encoding="utf-8")
            (out / OUTPUTS[1]).write_text(report, encoding="utf-8")
            summary = result["summary"]
            print(
                f"{summary['verdict']}: {summary['error']} erro(s), "
                f"{summary['warning']} aviso(s); resultado em {args.out}"
            )
        else:
            sys.stdout.write(as_json if args.format == "json" else report)
    except Exception as exc:  # noqa: BLE001 - qualquer falha interna vira código 2
        print(f"fes-doctor: falha interna: {exc}", file=sys.stderr)
        return 2
    return 1 if result["summary"]["error"] else 0


if __name__ == "__main__":
    sys.exit(main())
