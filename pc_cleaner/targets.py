"""Resolução dos alvos de limpeza por plataforma e variáveis de ambiente.

Nenhum caminho fixo de usuário: tudo vem de TEMP, LOCALAPPDATA, SystemRoot
ou dos diretórios padrão do sistema operacional.
"""
from __future__ import annotations

import os
import platform
import tempfile
from pathlib import Path


def _temp_usuario() -> Path:
    # TEMP/TMP do usuário; fallback para o temp do sistema.
    return Path(os.environ.get("TEMP") or os.environ.get("TMP") or tempfile.gettempdir())


def _temp_sistema() -> Path:
    if platform.system() == "Windows":
        raiz = os.environ.get("SystemRoot", r"C:\Windows")
        return Path(raiz) / "Temp"
    return Path("/tmp")


def _cache_navegadores() -> list[Path]:
    # Cache do Chrome, Edge e Firefox no perfil do usuário atual.
    if platform.system() == "Windows":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local"))
        roaming = Path(os.environ.get("APPDATA", Path.home() / "AppData/Roaming"))
        return [
            base / "Google/Chrome/User Data/Default/Cache",
            base / "Microsoft/Edge/User Data/Default/Cache",
            roaming / "Mozilla/Firefox/Profiles",
        ]
    return [Path.home() / ".cache/google-chrome", Path.home() / ".cache/mozilla"]


def _lixeira() -> Path:
    if platform.system() == "Windows":
        # $Recycle.Bin na unidade do sistema.
        unidade = os.environ.get("SystemDrive", "C:")
        return Path(unidade + "/") / "$Recycle.Bin"
    return Path.home() / ".local/share/Trash/files"


# Registro nome -> função que resolve o(s) caminho(s) do alvo.
_RESOLVEDORES = {
    "temp_usuario": lambda: [_temp_usuario()],
    "temp_sistema": lambda: [_temp_sistema()],
    "cache_navegadores": _cache_navegadores,
    "lixeira": lambda: [_lixeira()],
}


def resolver_alvos(nomes: list[str]) -> dict[str, list[Path]]:
    """Retorna {nome_do_alvo: [caminhos existentes]} para os alvos pedidos."""
    resultado: dict[str, list[Path]] = {}
    for nome in nomes:
        resolvedor = _RESOLVEDORES.get(nome)
        if resolvedor is None:
            continue  # alvo desconhecido é ignorado, nunca inventado
        existentes = [p for p in resolvedor() if p.exists()]
        if existentes:
            resultado[nome] = existentes
    return resultado
