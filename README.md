# Mural da Turma

Aplicação-âncora do curso Fundamentos de DevOps (IFC Araquari). Um mural de recados simples, feito para ser **levado até a nuvem**: o foco do curso é o que acontece ao redor do código, não o código.

## Rotas

| Rota | O que faz |
|---|---|
| `GET /health` | O processo está vivo (não consulta o banco) |
| `GET /ready` | O app está pronto: o banco responde (`503` se não) |
| `GET /version` | Versão em execução, vinda de `APP_VERSION` (padrão `dev`) |
| `GET /recados` | Lista os recados |
| `POST /recados` | Cria um recado (`autor` e `texto`) |
| `GET /` | Página do mural |

## Configuração (variáveis de ambiente)

| Variável | Padrão | Uso |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./mural.db` | Ex.: `postgresql+psycopg://usuario:senha@host:5432/banco` |
| `APP_VERSION` | `dev` | Mostrada em `/version`; o pipeline a define com o SHA do commit |

## Rodar localmente

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
pytest -q
uvicorn app.main:app --reload
```

## Observação

A página inicial insere os recados com `innerHTML`, sem escapar. É uma simplificação consciente, usada numa aula de segurança sobre XSS.

## Dockerfile, Compose e demais arquivos

Não fazem parte da `main`: os alunos os escrevem durante o curso. A branch `gabarito` traz a versão de referência, aula a aula.

## Tags: olhar uma aula específica

| Tag | O que é |
|---|---|
| `inicio` | Ponto de partida: só a aplicação (a `main`) |
| `aula-2.1` | Aula 2.1 (o que é um contêiner): sem mudança de código, mesmo estado de `inicio` |
| `aula-2.2` | Aula 2.2 (namespaces): sem mudança de código, mesmo estado de `inicio` |
| `aula-2.3` | Aula 2.3 (cgroups): sem mudança de código, mesmo estado de `inicio` |
| `aula-2.4` | Estado ao final da aula 2.4 (Dockerfile e `.dockerignore`) |
| `aula-2.5` | Estado ao final da aula 2.5 (Compose com Postgres): `compose.yaml` e `.env.example`; o `.env` não é versionado (`cp .env.example .env`) |
| `aula-2.6` | Estado ao final da aula 2.6 (persistência de dados): `compose.override.yaml` de desenvolvimento, com `./app` montado em `/app/app` (somente leitura) e o uvicorn com `--reload`; o Compose o junta ao `compose.yaml` sozinho (para ignorá-lo: `docker compose -f compose.yaml ...`) |
| `aula-2.7` | Estado ao final da aula 2.7 (imagens de produção): `Dockerfile` em dois estágios (*multi-stage*: dependências instaladas num estágio de build, imagem final só com o necessário), com `HEALTHCHECK` em `/health` feito com o `urllib` do Python; para testar a imagem de produção no Compose, sem o override: `docker compose -f compose.yaml up -d --build` |
| `aula-3.1` | Estado ao final da aula 3.1 (o que é integração contínua): `.github/workflows/ci.yml` mínimo, disparado por `push` e `pull_request`, com um job `testes` que faz o `actions/checkout` e imprime o SHA do commit, o evento e a data; ainda sem testes (entram na aula 3.2). Validado com o `actionlint`; o primeiro run só acontece depois que o repositório for enviado ao GitHub |

Novas tags surgem conforme as aulas são escritas. Aulas sem mudança de código apontam para o mesmo commit da aula anterior.

```bash
git tag --list                         # ver todas
git checkout aula-2.4                  # só olhar (HEAD solto)
git switch -c minha-aula-2.4 aula-2.4  # trabalhar a partir dela
git diff inicio aula-2.4               # ver o que a aula acrescentou
```
