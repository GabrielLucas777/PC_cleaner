"""Testes do robô com pasta temporária de mentira (tmp_path)."""
import os
import time
from pathlib import Path
from unittest.mock import patch

from pc_cleaner.config import Config
from pc_cleaner.engine import executar
from pc_cleaner.report import salvar_relatorios


def criar_arquivo(pasta: Path, nome: str, dias_atras: float) -> Path:
    """Cria arquivo com data de modificação de X dias atrás."""
    arquivo = pasta / nome
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    arquivo.write_text("conteudo de teste", encoding="utf-8")
    quando = time.time() - dias_atras * 86400
    os.utime(arquivo, (quando, quando))
    return arquivo


def config_base(**extra) -> Config:
    base = {"dias_minimos": 7, "dry_run": False}; base.update(extra); return Config(**base)


def test_apaga_arquivo_velho(tmp_path):
    velho = criar_arquivo(tmp_path, "velho.tmp", dias_atras=30)
    resultado = executar(config_base(), {"temp": [tmp_path]})
    assert not velho.exists()
    assert resultado.removidos == 1


def test_preserva_arquivo_novo(tmp_path):
    novo = criar_arquivo(tmp_path, "novo.tmp", dias_atras=1)
    resultado = executar(config_base(), {"temp": [tmp_path]})
    assert novo.exists()
    assert resultado.pulados == 1


def test_dry_run_nao_apaga(tmp_path):
    velho = criar_arquivo(tmp_path, "velho.tmp", dias_atras=30)
    resultado = executar(config_base(dry_run=True), {"temp": [tmp_path]})
    assert velho.exists()  # simulação não toca no arquivo
    assert resultado.itens[0].acao == "simulado"


def test_respeita_pasta_protegida(tmp_path):
    protegida = tmp_path / "importante"
    arquivo = criar_arquivo(protegida, "nao_apagar.tmp", dias_atras=60)
    config = config_base(pastas_protegidas=[str(protegida)])
    resultado = executar(config, {"temp": [tmp_path]})
    assert arquivo.exists()
    assert resultado.itens[0].motivo == "pasta protegida"


def test_relatorio_gerado(tmp_path):
    criar_arquivo(tmp_path, "velho.tmp", dias_atras=30)
    resultado = executar(config_base(), {"temp": [tmp_path]})
    csv_path, json_path = salvar_relatorios(resultado, tmp_path / "relatorios")
    assert csv_path.exists() and json_path.exists()
    assert "velho.tmp" in csv_path.read_text(encoding="utf-8")


def test_arquivo_em_uso_e_pulado(tmp_path):
    # Simula arquivo travado: unlink levanta PermissionError, como no Windows.
    velho = criar_arquivo(tmp_path, "travado.tmp", dias_atras=30)
    with patch.object(Path, "unlink", side_effect=PermissionError("em uso")):
        resultado = executar(config_base(), {"temp": [tmp_path]})
    assert velho.exists()
    assert resultado.itens[0].acao == "erro"
