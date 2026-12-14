"""Notificação opcional (webhook genérico ou Telegram), desligada por padrão."""
from __future__ import annotations

import json
import urllib.request


def _post_json(url: str, dados: dict) -> None:
    requisicao = urllib.request.Request(
        url,
        data=json.dumps(dados).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(requisicao, timeout=10):
        pass


def notificar(config_notify: dict, mensagem: str) -> bool:
    """Envia a mensagem se a notificação estiver ativa. Nunca quebra o robô."""
    if not config_notify.get("ativo"):
        return False
    try:
        if config_notify.get("webhook_url"):
            _post_json(config_notify["webhook_url"], {"text": mensagem})
            return True
        token = config_notify.get("telegram_token")
        chat = config_notify.get("telegram_chat_id")
        if token and chat:
            _post_json(f"https://api.telegram.org/bot{token}/sendMessage",
                       {"chat_id": chat, "text": mensagem})
            return True
    except Exception:
        return False  # notificação é acessório: falha aqui não para a limpeza
    return False
