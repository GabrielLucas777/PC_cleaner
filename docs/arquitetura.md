# Arquitetura do PC Cleaner

Autor: Gabriel Santos

O PC Cleaner é um robô RPA de manutenção de endpoint em Python. A regra
de ouro do projeto: **uma lógica só, duas cascas** — a interface gráfica
(CustomTkinter) e a linha de comando chamam exatamente a mesma engine,
config e relatório. Nada de regra duplicada na tela.

## Fluxo do robô

```
Gatilho ──► Regras ──► Ação ──► Relatório
   │           │          │          │
 clique,    idade,     apaga ou   CSV + JSON,
 agenda,    extensão,  simula,    resumo e
 --watch    proteção   pula em    notificação
                       uso
```

1. **Gatilho** — quem manda rodar: botão na interface, comando manual,
   Agendador de Tarefas do Windows ou o modo `--watch`
   (`scheduler.py`), que vigia percentual de disco e tamanho dos alvos.
2. **Regras** — `rules.py` decide arquivo a arquivo: idade mínima,
   extensões permitidas, tamanho mínimo e pastas protegidas.
3. **Ação** — `engine.py` varre só dentro das raízes dos alvos, nunca
   segue links, pula arquivo em uso sem forçar e, em dry-run, não apaga
   nada — só registra o que faria.
4. **Relatório** — `report.py` grava CSV e JSON auditáveis e monta o
   resumo; `notify.py` avisa por webhook/Telegram se estiver ativo.

## Módulos

| Módulo | Responsabilidade |
|---|---|
| `pc_cleaner/gui.py` | Janela CustomTkinter e callbacks testáveis |
| `pc_cleaner/cli.py` | Argumentos e rodada pela linha de comando |
| `pc_cleaner/config.py` | Leitura do `config.json` sobre padrões seguros |
| `pc_cleaner/targets.py` | Alvos por variável de ambiente/plataforma |
| `pc_cleaner/rules.py` | Decisão apagar/pular com motivo |
| `pc_cleaner/engine.py` | Varredura, ação e resultado da rodada |
| `pc_cleaner/report.py` | Relatório CSV/JSON e resumo legível |
| `pc_cleaner/scheduler.py` | Gatilhos e modo `--watch` |
| `pc_cleaner/notify.py` | Notificação webhook/Telegram (opcional) |
| `app.py` | Atalho para abrir a interface (`python app.py`) |

## Interface gráfica

A janela (`gui.py`) é dividida em duas partes de propósito:

- **Callbacks puros** — `validar_dias`, `montar_config` e
  `executar_rodada` não conhecem widget nenhum. Recebem o que foi
  marcado na tela, montam a `Config` sobre a base do `config.json`
  (preservando pastas protegidas, relatório e notificação) e chamam a
  engine. São testados em `tests/test_gui.py` sem display.
- **Janela** — `criar_janela()` importa o CustomTkinter só na hora de
  abrir, então o módulo importa mesmo sem a biblioteca instalada.
  A limpeza roda numa thread separada e o resultado volta para a tela
  com `after`, para a janela não congelar. A limpeza real sempre passa
  por um diálogo de confirmação antes de apagar qualquer arquivo.

## Segurança

- Dry-run ligado por padrão na config e na tela.
- Só apaga dentro dos alvos resolvidos; link simbólico nunca é seguido.
- Arquivo em uso ou sem permissão vira item `erro` no relatório.
- Pastas protegidas vencem qualquer outra regra.
