# TechFix OS | Versão didática modular

Sistema desktop de assistência técnica com Python, PySide6 e MySQL. Três abas, três tabelas e funções simples. Esta versão reorganiza a versão didática anterior e utiliza o mesmo banco `techfix_aula`, sem excluir registros ou exigir migração. Não é a versão de produção.

## Estrutura

```text
techfix-os-modular/
├── main.py                  # Inicializa a aplicação e encerra a conexão
├── banco.py                 # Conexão, SQL genérico e transações
├── servicos/
│   ├── __init__.py
│   ├── clientes.py          # Cadastro, validação e consulta de clientes
│   └── ordens.py            # OS, orçamento, status, histórico e consultas
├── telas/
│   ├── __init__.py
│   ├── janela.py            # Navegação entre as três abas
│   ├── clientes.py          # Cadastro e listagem de clientes
│   ├── nova_os.py           # Formulário de abertura de OS
│   ├── ordens.py            # Busca, tabela, status e histórico
│   └── componentes.py       # Botões e tabelas reutilizáveis
├── database/
│   └── schema.sql           # Banco, tabelas e relacionamentos
├── tests/
│   └── test_servicos.py     # Testes opcionais das regras
├── requirements.txt         # Bibliotecas externas
├── .env.example             # Modelo das credenciais
├── .gitignore
├── LICENSE
└── README.md
```

As telas chamam os serviços; os serviços utilizam `banco.py`. A interface não executa SQL. Para reduzir a complexidade, as consultas específicas e regras de negócio ficam juntas nos serviços de cada domínio, sem uma camada extra de repositórios. Os arquivos `__init__.py` apenas identificam os pacotes.

## Preparação

Requisitos: Python 3.12+ e MySQL 8. Abra a pasta do projeto no editor e execute:

```bash
python -m pip install -r requirements.txt
```

Bibliotecas: PySide6 (interface), PyMySQL (conexão MySQL), python-dotenv (configuração do `.env`). `sys`, `os`, `decimal` e `contextlib` são da biblioteca padrão.

No MySQL Workbench ou DBeaver, conectado como administrador, execute `database/schema.sql`. Caso ainda não exista o usuário da aplicação, crie-o com uma senha própria:

```sql
CREATE USER 'techfix_aula'@'localhost' IDENTIFIED BY 'troque_esta_senha';
GRANT SELECT, INSERT, UPDATE ON techfix_aula.* TO 'techfix_aula'@'localhost';
```

Copie `.env.example` para `.env`, ajuste as credenciais e execute:

```bash
python main.py
```

Se já utilizou a versão didática anterior, mantenha as credenciais e o banco existentes. Não execute comandos DROP. O script usa CREATE IF NOT EXISTS.

## Sequência de demonstração

| Ordem | Arquivo | Objetivo |
| --- | --- | --- |
| 1 | database/schema.sql | Entender as três tabelas e chaves estrangeiras |
| 2 | banco.py | Conectar, consultar, inserir e atualizar |
| 3 | main.py e telas/janela.py | Inicializar a janela e navegar |
| 4 | servicos/clientes.py e telas/clientes.py | Cadastrar e listar clientes |
| 5 | servicos/ordens.py e telas/nova_os.py | Abrir OS e registrar status inicial |
| 6 | telas/ordens.py | Buscar, alterar status e visualizar histórico |

Cadastre Maria Silva (86999990000), abra uma OS de Notebook com defeito “Não liga”, avance para Em diagnóstico e Aguardando aprovação (R$ 150), aprove escolhendo Em reparo, finalize e consulte o histórico. A recusa é registrada escolhendo Finalizado a partir de Aguardando aprovação. A aba Clientes agora também mostra os registros cadastrados; as abas atualizam os dados quando são abertas.

## Testes opcionais

```bash
python -m unittest discover -s tests -v
```

Os testes utilizam um adaptador SQLite em memória para verificar regras, buscas e rollback. Não validam a execução gráfica, o bloqueio concorrente `FOR UPDATE` nem a integração real MySQL. Para validar localmente, realize a sequência de demonstração e confirme a persistência após reiniciar o aplicativo.

## Limites e desafios

Mantidos: seis status, busca, orçamento total, aprovação/recusa, histórico, integridade referencial, SQL parametrizado e transações. Não há login, edição/exclusão, controle de peças ou permissões por operador. Como desafio, implemente edição de clientes, filtro de status ou cadastro separado de equipamentos.