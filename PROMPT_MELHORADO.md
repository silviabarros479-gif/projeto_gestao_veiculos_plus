# Prompt melhorado

Crie um sistema desktop completo em Python para gestão e vendas de veículos, com foco educacional, organizado em padrão MVC.

## Tecnologias obrigatórias

- Python
- MySQL
- PyMySQL
- Tkinter
- ttkbootstrap
- matplotlib
- reportlab para PDF
- openpyxl para Excel
- requests para integração FIPE
- pytest para testes

## Estrutura obrigatória

```text
gestao_veiculos_mvc_plus/
├── main.py
├── database.sql
├── requirements.txt
├── model/
├── controller/
├── view/
├── service/
├── util/
└── tests/
```

## Regras arquiteturais

- Model: acesso ao banco, SQL e CRUD.
- Controller: regras de negócio, validações e tratamento de erro.
- View: interface gráfica com ttkbootstrap.
- Service: integrações e tarefas auxiliares, como PDF, Excel, backup e FIPE.
- Util: funções utilitárias, como hash de senha.

## Entidades obrigatórias

- Usuários
- Clientes
- Funcionários
- Marcas
- Categorias
- Veículos
- Vendas
- Itens da venda
- Movimentos financeiros
- Logs do sistema

## Funcionalidades obrigatórias

- Login com senha criptografada.
- Perfis ADMIN, GERENTE e VENDEDOR.
- CRUD completo em todas as entidades.
- Dashboard com indicadores reais.
- Gráficos de barra, pizza e linha.
- Venda com carrinho.
- Validação de estoque.
- Baixa automática do estoque.
- Cancelamento com restauração do estoque.
- Movimentação financeira automática.
- Relatórios com filtro por período, status e cliente.
- Exportação para Excel.
- PDF da venda.
- Backup com mysqldump.
- Integração FIPE.
- Testes automatizados.

Todo código deve ser completo, funcional, didático, comentado e sem telas vazias.
