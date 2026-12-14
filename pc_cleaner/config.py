"""Leitura e validação da configuração do robô (config.json)."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

# Valores padrão seguros: simulação ligada até o usuário desligar de propósito.
PADRAO = {
    "dias_minimos": 7,
    "dry_run": True,
    "alvos": ["temp_usuario", "temp_sistema", "cache_navegadores", "lixeira"],
    "extensoes": [],            # vazio = qualquer extensão
    "tamanho_minimo_bytes": 0,  # 0 = qualquer tamanho
    "pastas_protegidas": [],    # caminhos que o robô nunca toca
    "relatorio_dir": "relatorios",
    "gatilho": {"disco_percentual": 85, "pasta_gb": 5, "intervalo_minutos": 60},
    "notify": {"ativo": False, "webhook_url": "", "telegram_token": "", "telegram_chat_id": ""},
}


@dataclass
class Config:
    """Configuração efetiva do robô, já mesclada com os padrões."""

    dias_minimos: int = 7
    dry_run: bool = True
    alvos: list = field(default_factory=lambda: list(PADRAO["alvos"]))
    extensoes: list = field(default_factory=list)
    tamanho_minimo_bytes: int = 0
    pastas_protegidas: list = field(default_factory=list)
    relatorio_dir: str = "relatorios"
    gatilho: dict = field(default_factory=lambda: dict(PADRAO["gatilho"]))
    notify: dict = field(default_factory=lambda: dict(PADRAO["notify"]))


def carregar_config(caminho: str | Path | None = None) -> Config:
    """Lê o config.json (se existir) e mescla sobre os padrões seguros."""
    dados = json.loads(json.dumps(PADRAO))  # cópia profunda dos padrões
    if caminho and Path(caminho).exists():
        with open(caminho, encoding="utf-8") as f:
            usuario = json.load(f)
        for chave, valor in usuario.items():
            # Dicionários aninhados (gatilho/notify) mesclam chave a chave.
            if isinstance(valor, dict) and isinstance(dados.get(chave), dict):
                dados[chave].update(valor)
            else:
                dados[chave] = valor
    # Normaliza extensões para ".tmp", ".log" etc.
    dados["extensoes"] = [e.lower() if e.startswith(".") else "." + e.lower()
                          for e in dados["extensoes"]]
    return Config(**{k: dados[k] for k in Config.__dataclass_fields__})
