# PC Cleaner — Robô RPA de manutenção de endpoint

Robô em Python que limpa arquivos temporários e caches sozinho, com regras,
relatório e gatilho automático. Nasceu de uma rotina real de suporte: máquina
lenta por disco cheio de temporário é chamado repetido, e chamado repetido
se automatiza.

## Como o robô funciona

**Gatilho → Regras → Ação → Relatório**

1. **Gatilho** — execução manual, agendamento no Windows ou modo `--watch`,
   que vigia o disco e as pastas e age quando o disco passa do percentual
   configurado ou os alvos somam mais que o limite em GB.
2. **Regras** — cada arquivo é avaliado: idade mínima em dias, extensões
   permitidas, tamanho mínimo e pastas protegidas que o robô nunca toca.
3. **Ação** — apaga o que passou nas regras, pula arquivo em uso sem forçar
   e registra o motivo de cada decisão. No modo `--dry-run` ele só simula.
4. **Relatório** — CSV e JSON com cada arquivo, tamanho, ação e motivo,
   mais um resumo no terminal e notificação opcional (webhook/Telegram).

## Alvos de limpeza

Resolvidos por variável de ambiente e plataforma, sem caminho fixo de usuário:

- `temp_usuario` — pasta Temp do usuário (`%TEMP%`)
- `temp_sistema` — `C:\Windows\Temp`
- `cache_navegadores` — cache do Chrome, Edge e Firefox
- `lixeira` — `$Recycle.Bin`

## Instalação

Requer Python 3.10+. O robô usa só a biblioteca padrão.

```bash
git clone https://github.com/GabrielLucas777/PC_cleaner.git
cd PC_cleaner
copy config.example.json config.json
```

## Uso

```bash
# Simulação: mostra o que apagaria, sem apagar nada (comece por aqui)
python -m pc_cleaner --dry-run --dias 7

# Execução real usando o config.json
python -m pc_cleaner --config config.json

# Robô vigiando: limpa sozinho quando o gatilho disparar
python -m pc_cleaner --watch --config config.json
```

## Configuração (`config.json`)

| Campo | O que faz |
|---|---|
| `dias_minimos` | Só apaga arquivo mais velho que isso |
| `dry_run` | `true` simula, `false` apaga de verdade |
| `alvos` | Quais alvos limpar |
| `extensoes` | Lista de extensões permitidas (vazio = todas) |
| `tamanho_minimo_bytes` | Ignora arquivo menor que isso |
| `pastas_protegidas` | Caminhos que o robô nunca toca |
| `gatilho` | Percentual de disco, limite em GB e intervalo do `--watch` |
| `notify` | Webhook ou Telegram ao terminar (desligado por padrão) |

## Agendamento no Windows

Para o robô rodar todo dia às 8h sem supervisão:

```bat
schtasks /create /tn "PC Cleaner" /tr "python -m pc_cleaner --config C:\caminho\config.json" /sc daily /st 08:00
```

## Segurança

- **Dry-run por padrão**: nada é apagado até você desligar a simulação.
- O robô só apaga **dentro dos alvos configurados** e nunca segue links.
- Arquivo em uso ou sem permissão é **pulado e registrado**, nunca forçado.
- Pastas protegidas são intocáveis, mesmo dentro de um alvo.
- Toda execução gera relatório auditável em CSV e JSON.

## Testes

```bash
pip install pytest
python -m pytest tests/ -q
```

Os testes cobrem: apagar arquivo velho, preservar arquivo novo, dry-run sem
apagar, pasta protegida, geração de relatório e arquivo em uso pulado.

## Estrutura

```
pc_cleaner/
  config.py     leitura do config.json
  targets.py    resolução dos alvos por plataforma
  rules.py      regras de decisão (apagar/pular)
  engine.py     motor de varredura e ação
  report.py     relatório CSV/JSON e resumo
  scheduler.py  gatilhos e modo --watch
  notify.py     notificação webhook/Telegram
  cli.py        linha de comando
tests/          testes automatizados
```
