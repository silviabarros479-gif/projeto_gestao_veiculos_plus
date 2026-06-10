# Sistema Desktop MVC - Gestão e Vendas de Veículos

Projeto educacional em Python com Tkinter, ttkbootstrap, MySQL, PyMySQL, matplotlib, PDF, Excel, backup e integração FIPE.

## Usuário inicial

- Usuário: `admin`
- Senha: `admin123`

## Instalação

```bash
pip install -r requirements.txt
```

## Criar banco

```bash
mysql -u root -p < database.sql
```

## Configurar banco

Edite `model/db.py` ou use variáveis de ambiente:

```bash
set DB_USER=root
set DB_PASSWORD=sua_senha
set DB_NAME=gestao_veiculos
```

No Linux/Mac use `export` em vez de `set`.

## Executar

```bash
python main.py
```

## Melhorias implementadas

- Login com senha criptografada por PBKDF2.
- Perfis de usuário: ADMIN, GERENTE e VENDEDOR.
- CRUD completo de usuários, clientes, funcionários, marcas, categorias, veículos, vendas, itens de venda e financeiro.
- Controle de estoque com baixa automática.
- Cancelamento de venda com restauração de estoque.
- Movimentação financeira automática em vendas e cancelamentos.
- Dashboard com indicadores reais e gráficos.
- Exportação de relatórios para Excel.
- Geração de PDF da venda.
- Backup automático com mysqldump.
- Integração FIPE via BrasilAPI.
- Testes básicos com pytest.

## Erros comuns

1. `No module named ttkbootstrap`: execute `pip install -r requirements.txt`.
2. `Access denied for user`: confira usuário e senha do MySQL em `model/db.py`.
3. `Unknown database`: execute `database.sql`.
4. `mysqldump não encontrado`: instale MySQL Server completo ou adicione o MySQL ao PATH.
5. Consulta FIPE falhou: verifique internet e código FIPE válido.
