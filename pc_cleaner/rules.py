"""Regras de decisão do robô: apagar, pular ou só reportar."""
from __future__ import annotations

import time
from enum import Enum
from pathlib import Path


class Decisao(Enum):
    APAGAR = "apagar"
    PULAR = "pular"


def _dentro_de(caminho: Path, pasta: Path) -> bool:
    """True se `caminho` está dentro de `pasta` (comparação de caminho real)."""
    try:
        caminho.resolve().relative_to(pasta.resolve())
        return True
    except (ValueError, OSError):
        return False


def decidir(arquivo: Path, *, dias_minimos: int, extensoes: list,
            tamanho_minimo_bytes: int, pastas_protegidas: list,
            agora: float | None = None) -> tuple[Decisao, str]:
    """Aplica as regras a um arquivo e devolve (decisão, motivo)."""
    agora = time.time() if agora is None else agora

    # 1. Pasta protegida: o robô nunca toca, sem exceção.
    for protegida in pastas_protegidas:
        if _dentro_de(arquivo, Path(protegida)):
            return Decisao.PULAR, "pasta protegida"

    try:
        stat = arquivo.stat()
    except OSError as erro:
        return Decisao.PULAR, f"sem acesso: {erro}"

    # 2. Idade mínima: arquivo recente pode estar em uso por um programa.
    idade_dias = (agora - stat.st_mtime) / 86400
    if idade_dias < dias_minimos:
        return Decisao.PULAR, f"recente ({idade_dias:.1f} dias)"

    # 3. Extensão fora da lista configurada.
    if extensoes and arquivo.suffix.lower() not in extensoes:
        return Decisao.PULAR, "extensão fora da lista"

    # 4. Tamanho mínimo configurado.
    if stat.st_size < tamanho_minimo_bytes:
        return Decisao.PULAR, "abaixo do tamanho mínimo"

    return Decisao.APAGAR, f"velho ({idade_dias:.1f} dias)"
