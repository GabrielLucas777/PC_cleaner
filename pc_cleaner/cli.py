"""Interface de linha de comando do robô.

Exemplos:
    python -m pc_cleaner --dry-run --dias 7
    python -m pc_cleaner --config config.json
    python -m pc_cleaner --watch --config config.json
"""
from __future__ import annotations

import argparse

from .config import carregar_config
from .engine import executar
from .notify import notificar
from .report import resumo_texto, salvar_relatorios
from .scheduler import vigiar
from .targets import resolver_alvos


def _rodada(config, motivo: str = "execução manual") -> None:
    """Uma rodada completa: resolve alvos, limpa, relata e notifica."""
    alvos = resolver_alvos(config.alvos)
    resultado = executar(config, alvos)
    csv_path, json_path = salvar_relatorios(resultado, config.relatorio_dir)
    texto = resumo_texto(resultado) + f"\nMotivo: {motivo}\nRelatórios: {csv_path} | {json_path}"
    print(texto)
    notificar(config.notify, texto)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="pc_cleaner",
        description="Robô RPA de manutenção de endpoint: limpa temporários "
                    "e caches com regras, relatório e gatilho automático.")
    parser.add_argument("--config", default="config.json",
                        help="arquivo de configuração (padrão: config.json)")
    parser.add_argument("--dry-run", action="store_true",
                        help="simula a limpeza sem apagar nada")
    parser.add_argument("--dias", type=int, default=None,
                        help="idade mínima dos arquivos em dias")
    parser.add_argument("--watch", action="store_true",
                        help="fica vigiando e limpa quando o gatilho disparar")
    args = parser.parse_args(argv)

    config = carregar_config(args.config)
    if args.dry_run:
        config.dry_run = True
    if args.dias is not None:
        config.dias_minimos = args.dias

    if args.watch:
        print("PC Cleaner vigiando... Ctrl+C para parar.")
        try:
            vigiar(config, resolver_alvos(config.alvos),
                   lambda motivo: _rodada(config, motivo))
        except KeyboardInterrupt:
            print("Robô parado pelo usuário.")
    else:
        _rodada(config)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
