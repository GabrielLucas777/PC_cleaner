"""Gatilhos do robô: modo --watch com disco cheio ou pasta grande."""
from __future__ import annotations

import shutil
import time
from pathlib import Path


def percentual_disco(caminho: str | Path = ".") -> float:
    """Percentual de uso do disco onde o caminho está."""
    uso = shutil.disk_usage(caminho)
    return uso.used / uso.total * 100


def tamanho_pasta_gb(raizes: list[Path]) -> float:
    """Tamanho somado (GB) dos arquivos dentro das raízes dos alvos."""
    total = 0
    for raiz in raizes:
        for arquivo in raiz.rglob("*"):
            try:
                if arquivo.is_file() and not arquivo.is_symlink():
                    total += arquivo.stat().st_size
            except OSError:
                continue
    return total / (1024 ** 3)


def gatilho_disparou(config, alvos: dict) -> tuple[bool, str]:
    """Decide se o robô deve agir agora, pelo disco ou pelo tamanho da pasta."""
    limite_disco = config.gatilho.get("disco_percentual", 85)
    if percentual_disco() >= limite_disco:
        return True, f"disco acima de {limite_disco}%"
    limite_pasta = config.gatilho.get("pasta_gb", 5)
    raizes = [r for lista in alvos.values() for r in lista]
    if raizes and tamanho_pasta_gb(raizes) >= limite_pasta:
        return True, f"alvos somando mais de {limite_pasta} GB"
    return False, "nenhum gatilho atingido"


def vigiar(config, alvos: dict, executar_rodada, max_ciclos: int | None = None):
    """Loop do modo --watch: checa o gatilho a cada intervalo e age se disparar.

    `executar_rodada(motivo)` é a função que roda a limpeza de verdade.
    `max_ciclos` existe para teste; em produção roda até Ctrl+C.
    """
    intervalo = max(1, int(config.gatilho.get("intervalo_minutos", 60))) * 60
    ciclos = 0
    while max_ciclos is None or ciclos < max_ciclos:
        disparou, motivo = gatilho_disparou(config, alvos)
        if disparou:
            executar_rodada(motivo)
        ciclos += 1
        if max_ciclos is None or ciclos < max_ciclos:
            time.sleep(intervalo)
