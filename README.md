<div align="center">

# 🧹 PC Cleaner

### Robô RPA de manutenção de endpoint

Limpa arquivos temporários e caches sozinho, com regras, relatório
e gatilho automático — pela interface gráfica ou pela linha de comando.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![CustomTkinter](https://img.shields.io/badge/CustomTkinter-GUI-1f6aa5?style=for-the-badge)
![Testes](https://img.shields.io/badge/testes-pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![Autor](https://img.shields.io/badge/autor-Gabriel%20Santos-6366F1?style=for-the-badge)

**por Gabriel Santos**

</div>

---

Nasceu de uma rotina real de suporte: máquina lenta por disco cheio de
temporário é chamado repetido, e chamado repetido se automatiza.

## ✨ O que ele faz

- 🖥️ **Interface gráfica em CustomTkinter** — marca os alvos, ajusta os dias
  e simula ou executa com dois cliques.
- 🤖 **Robô autônomo** — modo `--watch` vigia o disco e as pastas e limpa
  sozinho quando o gatilho dispara.
- 🛡️ **Seguro por padrão** — simulação (dry-run) ligada até você desligar;
  arquivo em uso é pulado, nunca forçado.
- 📊 **Relatório auditável** — CSV e JSON com cada arquivo, tamanho, ação
  e o motivo de cada decisão.
- 🔔 **Notificação opcional** — webhook ou Telegram ao terminar a rodada.

## 🖥️ Interface gráfica

```bash
pip install -r requirements.txt
python app.py
# ou
python -m pc_cleaner.gui
```

A janela abre em tema escuro, com tudo numa tela só:

| Área da tela | Para que serve |
|---|---|
| **Alvos de limpeza** | Checkboxes: Temp do usuário, Temp do sistema, cache dos navegadores e Lixeira |
| **Dias mínimos** | Só apaga arquivo mais velho que o número informado |
| **Simular (dry-run)** | Mostra o que seria apagado, sem apagar nada |
| **Executar limpeza** | Pede confirmação e apaga de verdade o que passar nas regras |
| **Resumo** | Removidos, pulados e espaço liberado da última rodada |
| **Log** | Andamento e resultado de cada execução |
| **Abrir relatório** | Abre o CSV gerado no programa padrão do sistema |

A interface é só a casca: ela reaproveita a mesma engine, config e
relatório da CLI. A limpeza roda fora da thread da janela, então a tela
não congela enquanto o robô trabalha.

## 🔄 Como o robô funciona

**Gatilho → Regras → Ação → Relatório**

1. **Gatilho** — clique na interface, execução manual, agendamento no
   Windows ou modo `--watch`, que vigia o disco e as pastas e age quando
   o disco passa do percentual configurado ou os alvos somam mais que o
   limite em GB.
2. **Regras** — cada arquivo é avaliado: idade mínima em dias, extensões
   permitidas, tamanho mínimo e pastas protegidas que o robô nunca toca.
3. **Ação** — apaga o que passou nas regras, pula arquivo em uso sem forçar
   e registra o motivo de cada decisão. No modo `--dry-run` ele só simula.
4. **Relatório** — CSV e JSON com cada arquivo, tamanho, ação e motivo,
   mais um resumo na tela/terminal e notificação opcional.

Detalhes de cada módulo em [docs/arquitetura.md](docs/arquitetura.md).

## 🎯 Alvos de limpeza

Resolvidos por variável de ambiente e plataforma, sem caminho fixo de usuário:

- `temp_usuario` — pasta Temp do usuário (`%TEMP%`)
- `temp_sistema` — `C:\Windows\Temp`
- `cache_navegadores` — cache do Chrome, Edge e Firefox
- `lixeira` — `$Recycle.Bin`

## 📦 Instalação

Requer Python 3.10+. A CLI e o robô usam só a biblioteca padrão;
o CustomTkinter é necessário apenas para a interface gráfica.

```bash
git clone https://github.com/GabrielLucas777/PC_cleaner.git
cd PC_cleaner
pip install -r requirements.txt
copy config.example.json config.json
```

## ▶️ Uso pela linha de comando

```bash
# Simulação: mostra o que apagaria, sem apagar nada (comece por aqui)
python -m pc_cleaner --dry-run --dias 7

# Execução real usando o config.json
python -m pc_cleaner --config config.json

# Robô vigiando: limpa sozinho quando o gatilho disparar
python -m pc_cleaner --watch --config config.json
```

## ⚙️ Configuração (`config.json`)

| Campo | O que faz |
|---|---|
| `dias_minimos` | Só apaga arquivo mais velho que isso |
| `dry_run` | `true` simula, `false` apaga de verdade |
| `alvos` | Quais alvos limpar |
| `extensoes` | Lista de extensões permitidas (vazio = todas) |
| `tamanho_minimo_bytes` | Ignora arquivo menor que isso |
| `pastas_protegidas` | Caminhos que o robô nunca toca |
| `relatorio_dir` | Pasta onde os relatórios CSV/JSON são gravados |
| `gatilho` | Percentual de disco, limite em GB e intervalo do `--watch` |
| `notify` | Webhook ou Telegram ao terminar (desligado por padrão) |

Na interface gráfica, alvos e dias mínimos vêm da tela; o restante
(pastas protegidas, relatório, notificação) continua vindo do `config.json`.

## 🗓️ Agendamento no Windows

Para o robô rodar todo dia às 8h sem supervisão:

```bat
schtasks /create /tn "PC Cleaner" /tr "python -m pc_cleaner --config C:\caminho\config.json" /sc daily /st 08:00
```

## 🛡️ Segurança

- **Dry-run por padrão**: nada é apagado até você desligar a simulação —
  e na interface a limpeza real ainda pede confirmação.
- O robô só apaga **dentro dos alvos configurados** e nunca segue links.
- Arquivo em uso ou sem permissão é **pulado e registrado**, nunca forçado.
- Pastas protegidas são intocáveis, mesmo dentro de um alvo.
- Toda execução gera relatório auditável em CSV e JSON.

## 🧪 Testes

```bash
pip install -r requirements.txt
python -m pytest tests/ -q
```

Os testes cobrem a engine (apagar arquivo velho, preservar arquivo novo,
dry-run sem apagar, pasta protegida, geração de relatório, arquivo em uso
pulado) e os callbacks da interface (validação de dias, montagem da config
a partir da tela e rodada completa em simulação), sem precisar de display.

## 🗂️ Estrutura

```
app.py                  ponto de entrada da interface gráfica
pc_cleaner/
  gui.py        interface CustomTkinter (janela + callbacks testáveis)
  config.py     leitura do config.json
  targets.py    resolução dos alvos por plataforma
  rules.py      regras de decisão (apagar/pular)
  engine.py     motor de varredura e ação
  report.py     relatório CSV/JSON e resumo
  scheduler.py  gatilhos e modo --watch
  notify.py     notificação webhook/Telegram
  cli.py        linha de comando
tests/          testes automatizados
docs/           documentação de arquitetura
```

---

<div align="center">

Feito por **Gabriel Santos** · Desenvolvedor Python | Automação & RPA

</div>
