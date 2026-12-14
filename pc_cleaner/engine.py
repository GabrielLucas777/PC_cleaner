"""Motor do robô: varre os alvos, decide e age (ou simula, no dry-run)."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .config import Config
from .rules import Decisao, decidir


@dataclass
class ItemRelatorio:
    """Uma linha do relatório: o que aconteceu com cada arquivo."""

    alvo: str
    caminho: str
    tamanho_bytes: int
    acao: str   # removido | simulado | pulado | erro
    motivo: str


@dataclass
class Resultado:
    """Resumo de uma execução completa do robô."""

    itens: list = field(default_factory=list)
    dry_run: bool = True

    @property
    def removidos(self) -> int:
        return sum(1 for i in self.itens if i.acao in ("removido", "simulado"))

    @property
    def pulados(self) -> int:
        return sum(1 for i in self.itens if i.acao == "pulado")

    @property
    def bytes_liberados(self) -> int:
        return sum(i.tamanho_bytes for i in self.itens
                   if i.acao in ("removido", "simulado"))


def _arquivos_do_alvo(raiz: Path):
    """Itera só arquivos dentro da raiz do alvo, sem seguir links."""
    for caminho in raiz.rglob("*"):
        # Symlink nunca é seguido nem apagado: pode apontar para fora do alvo.
        if caminho.is_symlink():
            continue
        if caminho.is_file():
            yield caminho


def executar(config: Config, alvos: dict[str, list[Path]]) -> Resultado:
    """Executa uma rodada de limpeza nos alvos resolvidos.

    Segurança: o robô só apaga arquivos dentro das raízes dos alvos,
    pula arquivo em uso/sem permissão sem forçar e, em dry-run,
    não apaga nada — só reporta o que faria.
    """
    resultado = Resultado(dry_run=config.dry_run)

    for nome_alvo, raizes in alvos.items():
        for raiz in raizes:
            for arquivo in _arquivos_do_alvo(raiz):
                try:
                    tamanho = arquivo.stat().st_size
                except OSError:
                    tamanho = 0

                decisao, motivo = decidir(
                    arquivo,
                    dias_minimos=config.dias_minimos,
                    extensoes=config.extensoes,
                    tamanho_minimo_bytes=config.tamanho_minimo_bytes,
                    pastas_protegidas=config.pastas_protegidas,
                )

                if decisao is Decisao.PULAR:
                    resultado.itens.append(ItemRelatorio(
                        nome_alvo, str(arquivo), tamanho, "pulado", motivo))
                    continue

                if config.dry_run:
                    resultado.itens.append(ItemRelatorio(
                        nome_alvo, str(arquivo), tamanho, "simulado", motivo))
                    continue

                # Ação real: arquivo em uso gera PermissionError/OSError
                # e é pulado com registro, nunca forçado.
                try:
                    arquivo.unlink()
                    acao, detalhe = "removido", motivo
                except OSError as erro:
                    acao, detalhe = "erro", f"em uso ou sem permissão: {erro}"
                resultado.itens.append(ItemRelatorio(
                    nome_alvo, str(arquivo), tamanho, acao, detalhe))

    return resultado
