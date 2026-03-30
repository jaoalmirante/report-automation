# 📊 Automação de Relatórios

Geração automática de relatórios financeiros com Python, SQLite e openpyxl.

Conecta a um banco de dados SQLite local, executa queries SQL analíticas,
transforma os resultados com pandas e exporta um relatório Excel formatado
com gráficos — agendado para rodar automaticamente via CLI.

## Stack

| Camada       | Ferramenta    |
|--------------|---------------|
| Banco        | SQLite 3      |
| Dados        | pandas 2.2    |
| Relatório    | openpyxl 3.1  |
| Dados falsos | Faker         |
| Testes       | pytest        |
| Agendamento  | schedule      |

## Estrutura do projeto
```
report-automation/
├── data/          # Banco SQLite (gerado pelo seed)
├── output/        # Relatórios gerados
├── queries/       # Queries SQL analíticas
├── src/           # Módulos da aplicação
├── tests/         # Testes unitários
└── main.py        # Entrypoint CLI
```

## Como rodar
```bash
# 1. Criar e ativar o ambiente virtual
python -m venv .venv && source .venv/bin/activate

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Popular o banco com dados sintéticos
python -m src.seed

# 4. Gerar o relatório
python main.py
```

## Exemplo de saída

> Screenshot será adicionado após a primeira execução completa.

---

*Projeto de portfólio*