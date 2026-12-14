"""Testes dos callbacks da GUI, sem abrir janela (sem display).

A janela em si é CustomTkinter; o que se testa aqui é a lógica que ela
chama: validação de dias, montagem da config e a rodada completa.
"""
import os
import time
from pathlib import Path

import pytest

from pc_cleaner.config import Config
from pc_cleaner.gui import (ALVOS_GUI, executar_rodada, montar_config,
                            texto_resumo, validar_dias)


def criar_arquivo(pasta: Path, nome: str, dias_atras: float) -> Path:
    arquivo = pasta / nome
    arquivo.write_text("conteudo de teste", encoding="utf-8")
    quando = time.time() - dias_atras * 86400
    os.utime(arquivo, (quando, quando))
    return arquivo


def test_validar_dias_aceita_inteiro():
    assert validar_dias("7") == 7
    assert validar_dias(" 0 ") == 0


@pytest.mark.parametrize("texto", ["", "abc", "1.5", "-3"])
def test_validar_dias_rejeita_invalido(texto):
    with pytest.raises(ValueError):
        validar_dias(texto)


def test_montar_config_aplica_tela_sobre_base():
    base = Config(pastas_protegidas=["C:/importante"], relatorio_dir="rel")
    config = montar_config(["temp_usuario", "lixeira"], 14, True, base)
    assert config.alvos == ["temp_usuario", "lixeira"]
    assert config.dias_minimos == 14
    assert config.dry_run is True
    # O resto da config.json é preservado, não duplicado na GUI.
    assert config.pastas_protegidas == ["C:/importante"]
    assert config.relatorio_dir == "rel"


def test_montar_config_exige_alvo_valido():
    with pytest.raises(ValueError):
        montar_config([], 7, True, Config())
    with pytest.raises(ValueError):
        montar_config(["pasta_inventada"], 7, True, Config())


def test_alvos_gui_batem_com_os_da_engine():
    nomes = {nome for nome, _ in ALVOS_GUI}
    assert nomes == {"temp_usuario", "temp_sistema",
                     "cache_navegadores", "lixeira"}


def test_executar_rodada_simula_e_gera_relatorio(tmp_path):
    velho = criar_arquivo(tmp_path, "velho.tmp", dias_atras=30)
    config = montar_config(["temp_usuario"], 7, True,
                           Config(relatorio_dir=str(tmp_path / "relatorios")))
    resultado, csv_path, json_path = executar_rodada(
        config, alvos={"temp_usuario": [tmp_path]})
    assert velho.exists()  # dry-run da GUI também não apaga nada
    assert resultado.removidos == 1
    assert csv_path.exists() and json_path.exists()
    assert "SIMULAÇÃO" in texto_resumo(resultado, csv_path, json_path)
