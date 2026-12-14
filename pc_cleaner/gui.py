"""Interface gráfica do PC Cleaner em CustomTkinter.

Autor: Gabriel Santos

A janela é só a casca: toda a lógica de limpeza continua na engine,
na config e no relatório que a CLI já usa. As funções de callback
(`montar_config`, `validar_dias`, `executar_rodada`) ficam separadas
da janela de propósito, para poderem ser testadas sem display.

Uso:
    python -m pc_cleaner.gui
    python app.py
"""
from __future__ import annotations

import os
import subprocess
import sys
import threading
from dataclasses import replace
from pathlib import Path

from .config import Config, carregar_config
from .engine import Resultado, executar
from .report import bytes_legivel, resumo_texto, salvar_relatorios
from .targets import resolver_alvos

AUTOR = "Gabriel Santos"
TITULO = "PC Cleaner"

# Alvos exibidos na tela: (nome interno, rótulo amigável).
ALVOS_GUI = [
    ("temp_usuario", "Temp do usuário (%TEMP%)"),
    ("temp_sistema", "Temp do sistema (C:\\Windows\\Temp)"),
    ("cache_navegadores", "Cache dos navegadores (Chrome, Edge, Firefox)"),
    ("lixeira", "Lixeira ($Recycle.Bin)"),
]


# ---------------------------------------------------------------------------
# Lógica dos callbacks (sem janela: testável em qualquer ambiente)
# ---------------------------------------------------------------------------

def validar_dias(texto: str) -> int:
    """Converte o campo de dias mínimos; levanta ValueError se inválido."""
    texto = (texto or "").strip()
    if not texto:
        raise ValueError("Informe a idade mínima em dias.")
    try:
        dias = int(texto)
    except ValueError:
        raise ValueError("Dias mínimos precisa ser um número inteiro.") from None
    if dias < 0:
        raise ValueError("Dias mínimos não pode ser negativo.")
    return dias


def montar_config(alvos_selecionados: list[str], dias_minimos: int,
                  dry_run: bool, base: Config | None = None) -> Config:
    """Monta a Config da rodada a partir do que foi marcado na tela.

    Parte da config carregada do config.json (pastas protegidas, relatório,
    notify etc. são preservados) e sobrescreve só alvos, dias e dry-run.
    """
    if not alvos_selecionados:
        raise ValueError("Selecione pelo menos um alvo de limpeza.")
    conhecidos = {nome for nome, _ in ALVOS_GUI}
    invalidos = [a for a in alvos_selecionados if a not in conhecidos]
    if invalidos:
        raise ValueError(f"Alvo desconhecido: {', '.join(invalidos)}")
    config = base if base is not None else carregar_config("config.json")
    return replace(config, alvos=list(alvos_selecionados),
                   dias_minimos=dias_minimos, dry_run=dry_run)


def executar_rodada(config: Config,
                    alvos: dict[str, list[Path]] | None = None
                    ) -> tuple[Resultado, Path, Path]:
    """Uma rodada completa reaproveitando engine + relatório da CLI.

    `alvos` pode ser injetado nos testes; no uso normal os caminhos são
    resolvidos por variável de ambiente/plataforma, sem caminho fixo.
    """
    resolvidos = alvos if alvos is not None else resolver_alvos(config.alvos)
    resultado = executar(config, resolvidos)
    csv_path, json_path = salvar_relatorios(resultado, config.relatorio_dir)
    return resultado, csv_path, json_path


def texto_resumo(resultado: Resultado, csv_path: Path, json_path: Path) -> str:
    """Resumo exibido na área de log ao fim da rodada."""
    return (resumo_texto(resultado)
            + f"\nRelatórios: {csv_path} | {json_path}")


def abrir_arquivo(caminho: str | Path) -> None:
    """Abre o relatório no programa padrão de cada sistema."""
    caminho = str(caminho)
    if sys.platform.startswith("win"):
        os.startfile(caminho)  # noqa: S606 - abrir relatório a pedido do usuário
    elif sys.platform == "darwin":
        subprocess.Popen(["open", caminho])
    else:
        subprocess.Popen(["xdg-open", caminho])


# ---------------------------------------------------------------------------
# Janela (CustomTkinter importado aqui dentro: o módulo importa sem display
# e sem a biblioteca instalada; ela só é exigida ao abrir a interface)
# ---------------------------------------------------------------------------

def criar_janela():
    """Constrói e devolve a janela principal, ainda sem entrar no mainloop."""
    import customtkinter as ctk

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    janela = ctk.CTk()
    janela.title(f"{TITULO} — {AUTOR}")
    janela.geometry("640x620")
    janela.minsize(560, 540)

    estado = {"relatorio_csv": None, "rodando": False}
    config_base = carregar_config("config.json")

    # Cabeçalho -------------------------------------------------------------
    ctk.CTkLabel(janela, text=TITULO,
                 font=ctk.CTkFont(size=26, weight="bold")).pack(pady=(18, 0))
    ctk.CTkLabel(janela,
                 text=f"Robô RPA de manutenção de endpoint · por {AUTOR}",
                 text_color="gray").pack(pady=(0, 14))

    # Alvos -----------------------------------------------------------------
    quadro_alvos = ctk.CTkFrame(janela)
    quadro_alvos.pack(fill="x", padx=20, pady=6)
    ctk.CTkLabel(quadro_alvos, text="Alvos de limpeza",
                 font=ctk.CTkFont(size=15, weight="bold")).pack(
                     anchor="w", padx=14, pady=(10, 4))

    caixas: dict[str, object] = {}
    for nome, rotulo in ALVOS_GUI:
        var = ctk.BooleanVar(value=nome in config_base.alvos)
        ctk.CTkCheckBox(quadro_alvos, text=rotulo, variable=var).pack(
            anchor="w", padx=14, pady=3)
        caixas[nome] = var
    ctk.CTkLabel(quadro_alvos, text="", height=4).pack()

    # Dias mínimos ----------------------------------------------------------
    quadro_dias = ctk.CTkFrame(janela)
    quadro_dias.pack(fill="x", padx=20, pady=6)
    ctk.CTkLabel(quadro_dias,
                 text="Só apagar arquivo mais velho que (dias):").pack(
                     side="left", padx=14, pady=12)
    campo_dias = ctk.CTkEntry(quadro_dias, width=70)
    campo_dias.insert(0, str(config_base.dias_minimos))
    campo_dias.pack(side="left", padx=6, pady=12)

    # Botões de ação --------------------------------------------------------
    quadro_botoes = ctk.CTkFrame(janela, fg_color="transparent")
    quadro_botoes.pack(fill="x", padx=20, pady=10)
    botao_simular = ctk.CTkButton(quadro_botoes, text="Simular (dry-run)",
                                  width=180)
    botao_simular.pack(side="left", padx=(0, 8))
    botao_executar = ctk.CTkButton(quadro_botoes, text="Executar limpeza",
                                   width=180, fg_color="#b3261e",
                                   hover_color="#8c1d18")
    botao_executar.pack(side="left", padx=8)
    botao_relatorio = ctk.CTkButton(quadro_botoes, text="Abrir relatório",
                                    width=150, state="disabled")
    botao_relatorio.pack(side="left", padx=8)

    # Resumo rápido ---------------------------------------------------------
    rotulo_resumo = ctk.CTkLabel(
        janela, text="Removidos: —   Pulados: —   Espaço liberado: —",
        font=ctk.CTkFont(size=14, weight="bold"))
    rotulo_resumo.pack(pady=(2, 6))

    # Área de log -----------------------------------------------------------
    log = ctk.CTkTextbox(janela, height=170)
    log.pack(fill="both", expand=True, padx=20, pady=(0, 16))
    log.insert("end", "Pronto. Comece pela simulação: ela mostra o que seria "
                      "apagado, sem apagar nada.\n")
    log.configure(state="disabled")

    def registrar(texto: str) -> None:
        log.configure(state="normal")
        log.insert("end", texto + "\n")
        log.see("end")
        log.configure(state="disabled")

    def travar_botoes(travado: bool) -> None:
        estado["rodando"] = travado
        botao_simular.configure(state="disabled" if travado else "normal")
        botao_executar.configure(state="disabled" if travado else "normal")

    def concluir(resultado: Resultado, csv_path: Path, json_path: Path):
        # Volta para a thread da janela antes de mexer nos widgets.
        def atualizar():
            travar_botoes(False)
            estado["relatorio_csv"] = csv_path
            botao_relatorio.configure(state="normal")
            rotulo_resumo.configure(
                text=f"Removidos: {resultado.removidos}   "
                     f"Pulados: {resultado.pulados}   "
                     f"Espaço liberado: {bytes_legivel(resultado.bytes_liberados)}")
            registrar(texto_resumo(resultado, csv_path, json_path))
        janela.after(0, atualizar)

    def falhar(mensagem: str):
        janela.after(0, lambda: (travar_botoes(False),
                                 registrar(f"Erro: {mensagem}")))

    def rodar(dry_run: bool) -> None:
        if estado["rodando"]:
            return
        try:
            dias = validar_dias(campo_dias.get())
            selecionados = [nome for nome, var in caixas.items() if var.get()]
            config = montar_config(selecionados, dias, dry_run, config_base)
        except ValueError as erro:
            registrar(f"Erro: {erro}")
            return

        modo = "simulação" if dry_run else "limpeza real"
        registrar(f"Iniciando {modo} nos alvos: {', '.join(config.alvos)} "
                  f"(arquivos com mais de {config.dias_minimos} dias)...")
        travar_botoes(True)

        def trabalho():
            try:
                resultado, csv_path, json_path = executar_rodada(config)
            except Exception as erro:  # mostra na tela, nunca quebra a janela
                falhar(str(erro))
                return
            concluir(resultado, csv_path, json_path)

        # Engine roda fora da thread da janela para a tela não congelar.
        threading.Thread(target=trabalho, daemon=True).start()

    def confirmar_e_executar() -> None:
        # Limpeza real só depois de confirmação explícita do usuário.
        dialogo = ctk.CTkToplevel(janela)
        dialogo.title("Confirmar limpeza")
        dialogo.geometry("420x170")
        dialogo.transient(janela)
        dialogo.grab_set()
        ctk.CTkLabel(
            dialogo,
            text="Isso apaga de verdade os arquivos que passarem nas regras.\n"
                 "Arquivo em uso é pulado e tudo fica no relatório.\n"
                 "Quer continuar?",
            justify="center").pack(pady=(18, 12), padx=16)

        def fechar_e_rodar():
            dialogo.destroy()
            rodar(dry_run=False)

        botoes = ctk.CTkFrame(dialogo, fg_color="transparent")
        botoes.pack(pady=6)
        ctk.CTkButton(botoes, text="Cancelar", width=120,
                      command=dialogo.destroy).pack(side="left", padx=6)
        ctk.CTkButton(botoes, text="Apagar agora", width=140,
                      fg_color="#b3261e", hover_color="#8c1d18",
                      command=fechar_e_rodar).pack(side="left", padx=6)

    def abrir_relatorio() -> None:
        if estado["relatorio_csv"] is not None:
            abrir_arquivo(estado["relatorio_csv"])

    botao_simular.configure(command=lambda: rodar(dry_run=True))
    botao_executar.configure(command=confirmar_e_executar)
    botao_relatorio.configure(command=abrir_relatorio)
    return janela


def main() -> int:
    """Abre a interface gráfica do PC Cleaner."""
    try:
        janela = criar_janela()
    except ImportError:
        print("CustomTkinter não instalado. Rode: pip install -r requirements.txt",
              file=sys.stderr)
        return 1
    janela.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
