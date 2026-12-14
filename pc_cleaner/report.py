"""Relatório da execução em CSV e JSON, mais o resumo no terminal."""
from __future__ import annotations

import csv
import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from .engine import Resultado


def bytes_legivel(valor: int) -> str:
    """Converte bytes para KB/MB/GB legível."""
    for unidade in ("B", "KB", "MB", "GB"):
        if valor < 1024 or unidade == "GB":
            return f"{valor:.1f} {unidade}" if unidade != "B" else f"{valor} B"
        valor /= 1024
    return f"{valor:.1f} GB"


def resumo_texto(resultado: Resultado) -> str:
    """Resumo curto da rodada, para terminal e notificação."""
    modo = "SIMULAÇÃO (dry-run)" if resultado.dry_run else "EXECUÇÃO REAL"
    return (
        f"PC Cleaner — {modo}\n"
        f"Arquivos removidos/simulados: {resultado.removidos}\n"
        f"Arquivos pulados: {resultado.pulados}\n"
        f"Espaço liberado: {bytes_legivel(resultado.bytes_liberados)}"
    )


def salvar_relatorios(resultado: Resultado, diretorio: str | Path) -> tuple[Path, Path]:
    """Grava relatorio-<data>.csv e .json e devolve os dois caminhos."""
    pasta = Path(diretorio)
    pasta.mkdir(parents=True, exist_ok=True)
    carimbo = datetime.now().strftime("%Y%m%d-%H%M%S")
    caminho_csv = pasta / f"relatorio-{carimbo}.csv"
    caminho_json = pasta / f"relatorio-{carimbo}.json"

    # CSV: uma linha por arquivo, abre direto no Excel.
    with open(caminho_csv, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(
            f, fieldnames=["alvo", "caminho", "tamanho_bytes", "acao", "motivo"])
        escritor.writeheader()
        for item in resultado.itens:
            escritor.writerow(asdict(item))

    # JSON: resumo + itens, para outro sistema consumir.
    dados = {
        "gerado_em": datetime.now().isoformat(timespec="seconds"),
        "dry_run": resultado.dry_run,
        "removidos": resultado.removidos,
        "pulados": resultado.pulados,
        "bytes_liberados": resultado.bytes_liberados,
        "itens": [asdict(i) for i in resultado.itens],
    }
    caminho_json.write_text(json.dumps(dados, ensure_ascii=False, indent=2),
                            encoding="utf-8")
    return caminho_csv, caminho_json
