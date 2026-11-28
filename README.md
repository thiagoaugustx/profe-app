# Profê

Assistente pessoal para professores. O projeto está na **Fase 00 — Concepção**.
O ambiente local foi verificado. Os requisitos e o escopo do MVP estão em descoberta.

## Ambiente verificado

- Python 3.14.10
- Django 5.2.19 LTS
- SQLite na configuração local do Django

## Executar no Windows

Abra o PowerShell na raiz do repositório. Com o Python Install Manager e o
Python 3.14 instalados, crie o ambiente em uma cópia nova do projeto e
instale as dependências registradas:

```powershell
pymanager exec -V:3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Na mesma sessão do PowerShell, gere uma chave temporária, valide a
configuração e inicie o servidor:

```powershell
$env:DJANGO_SECRET_KEY = (.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))")
$env:DJANGO_DEBUG = "1"
.\.venv\Scripts\python.exe .\manage.py check
.\.venv\Scripts\python.exe .\manage.py runserver 127.0.0.1:8000
```

Abra http://127.0.0.1:8000/. Para encerrar o servidor, pressione **Ctrl + C**.
A chave fica disponível apenas na sessão em que foi gerada.

As primeiras migrations aguardam a decisão sobre autenticação e modelo de
usuário. O aviso de migrations pendentes é esperado ao testar a página inicial.
## Verificação automática

O fluxo [Verificar Django](https://github.com/thiagoaugustx/profe-app/actions/workflows/verificar-django.yml)
roda a cada push na `main` e a cada atualização de um pull request para a `main`.

Ele instala as dependências, confere os pacotes com `pip check` e valida
a configuração do Django com `manage.py check`.
