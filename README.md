# 📊 Automação de Relatórios Financeiros

Pipeline Python que conecta a um banco SQLite, executa queries analíticas,
transforma os dados com pandas e exporta um relatório Excel formatado com
gráficos — executável via CLI com suporte a agendamento automático.

Inspirado em processos reais de automação contábil.

---

## Demonstração

> *(![alt text](image.png))*

---

## Stack

| Camada       | Ferramenta       | Versão |
|--------------|------------------|--------|
| Banco        | SQLite           | 3      |
| Dados        | pandas           | 3.0    |
| Relatório    | openpyxl         | 3.1    |
| Dados falsos | Faker            | 40.11   |
| Testes       | pytest           | 9.0    |
| Agendamento  | schedule         | 1.2    |

---

## Estrutura do projeto
```
report-automation/
├── data/
│   └── schema.sql          # Definição do banco
├── output/                 # Relatórios gerados (não versionado)
├── queries/
│   ├── revenue_by_month.sql
│   ├── top_clients.sql
│   ├── overdue_summary.sql
│   └── payment_methods.sql
├── src/
│   ├── db.py               # Conexão e execução de queries
│   ├── transform.py        # Enriquecimento de dados com pandas
│   ├── report.py           # Geração do Excel com openpyxl
│   └── seed.py             # Seed de dados sintéticos
├── tests/
│   ├── test_transform.py   # Testes unitários
│   └── test_db.py          # Testes de integração
├── main.py                 # Entrypoint CLI
└── requirements.txt
```

---

## Como rodar

**1. Clonar e instalar dependências**
```bash
git clone https://github.com/seu-usuario/report-automation.git
cd report-automation
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

**2. Popular o banco com dados sintéticos**
```bash
python -m src.seed
```

**3. Gerar o relatório**
```bash
python main.py
```

**4. Opções disponíveis**
```bash
python main.py --help

# Banco e diretório customizados
python main.py --db data/database.db --out output

# Modo agendado (executa a cada 60 minutos)
python main.py --schedule 60
```

**5. Rodar os testes**
```bash
pytest tests/ -v
```

---

## Relatório gerado

O arquivo `.xlsx` contém 4 abas:

| Aba              | Conteúdo                                              |
|------------------|-------------------------------------------------------|
| Resumo           | KPIs executivos + gráfico de receita mensal           |
| Receita Mensal   | Tabela completa com crescimento MoM e taxas           |
| Top Clientes     | Ranking dos 10 maiores clientes por receita recebida  |
| Inadimplência    | Breakdown por segmento + distribuição de pagamentos   |

---

## Pipeline de dados
```
SQLite → queries/*.sql → pandas → openpyxl → .xlsx
```

1. `src/db.py` — executa os arquivos `.sql` e retorna DataFrames
2. `src/transform.py` — calcula métricas derivadas (MoM, taxas, KPIs)
3. `src/report.py` — formata e exporta o Excel com gráficos embutidos
4. `main.py` — orquestra o pipeline via CLI com logging estruturado

---

*Projeto de portfólio*