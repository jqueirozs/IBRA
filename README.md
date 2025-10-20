# Sistema Interno IBRASV

Aplicativo web Django para operação itinerante de saúde visual da IBRASV, cobrindo fechamento, triagem, atendimento clínico, ótica, laboratório, entrega e financeiro.

## Pré-requisitos

- Python 3.12
- Virtualenv (opcional)

## Como executar

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data  # cria usuário admin/admin123 e dados de exemplo
python manage.py runserver
```

Acesse `http://localhost:8000/` e autentique-se com `admin / admin123`.

## Principais recursos do V1

- Autenticação para perfis internos (use o Django Admin para criar grupos/perfis adicionais).
- Cadastros principais: Local, Equipe, Pessoas, Triagens, Atendimentos, Receitas, Pedidos, Pagamentos, Lotes de Laboratório, Entregas, Caixa e Despesas.
- Fluxo operacional ponta a ponta com páginas dedicadas para cada etapa.
- Visualização dos calendários de Triagem, Atendimento e Entrega por Local.
- Geração de PDFs simples (Recibo de Triagem, Ficha de Atendimento, Pedido e Comprovante de Entrega).
- Controle financeiro básico por equipe com registro de caixa e despesas.
- Comando `seed_data` que popula dados de exemplo para testar o fluxo completo.

## Testes rápidos

O projeto utiliza o banco SQLite para desenvolvimento. Para iniciar com dados vazios basta excluir `db.sqlite3` e executar novamente `migrate` e `seed_data` conforme necessário.
