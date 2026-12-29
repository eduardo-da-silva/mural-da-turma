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
| `aula-1.1` | Aula 1.1 (o que é DevOps e como o curso funciona): sem mudança de código, mesmo estado de `inicio` |
| `aula-1.2` | Aula 1.2 (Git por dentro: commits, histórico e Conventional Commits): sem mudança de código, mesmo estado de `inicio` |
| `aula-1.3` | Aula 1.3 (branches, merge e conflitos): sem mudança de código, mesmo estado de `inicio` |
| `aula-1.4` | Aula 1.4 (repositório remoto, pull requests e revisão): sem mudança de código, mesmo estado de `inicio` |
| `aula-2.1` | Aula 2.1 (o que é um contêiner): sem mudança de código, mesmo estado de `inicio` |
| `aula-2.2` | Aula 2.2 (namespaces): sem mudança de código, mesmo estado de `inicio` |
| `aula-2.3` | Aula 2.3 (cgroups): sem mudança de código, mesmo estado de `inicio` |
| `aula-2.4` | Estado ao final da aula 2.4 (Dockerfile e `.dockerignore`) |
| `aula-2.5` | Estado ao final da aula 2.5 (Compose com Postgres): `compose.yaml` e `.env.example`; o `.env` não é versionado (`cp .env.example .env`) |
| `aula-2.6` | Estado ao final da aula 2.6 (persistência de dados): `compose.override.yaml` de desenvolvimento, com `./app` montado em `/app/app` (somente leitura) e o uvicorn com `--reload`; o Compose o junta ao `compose.yaml` sozinho (para ignorá-lo: `docker compose -f compose.yaml ...`) |
| `aula-2.7` | Estado ao final da aula 2.7 (imagens de produção): `Dockerfile` em dois estágios (*multi-stage*: dependências instaladas num estágio de build, imagem final só com o necessário), com `HEALTHCHECK` em `/health` feito com o `urllib` do Python; para testar a imagem de produção no Compose, sem o override: `docker compose -f compose.yaml up -d --build` |
| `aula-3.1` | Estado ao final da aula 3.1 (o que é integração contínua): `.github/workflows/ci.yml` mínimo, disparado por `push` e `pull_request`, com um job `testes` que faz o `actions/checkout` e imprime o SHA do commit, o evento e a data; ainda sem testes (entram na aula 3.2). Validado com o `actionlint`; o primeiro run só acontece depois que o repositório for enviado ao GitHub |
| `aula-3.2` | Estado ao final da aula 3.2 (pipeline de testes): o `ci.yml` dispara em `push` só na `main` e em `pull_request`; o job `testes` usa um serviço `postgres:16` com healthcheck, o `actions/setup-python` (Python 3.13, cache do pip), instala o `requirements-dev.txt`, roda o `pytest -q` e faz um teste de integração (uvicorn com `DATABASE_URL` apontando para o serviço, `/ready` e um recado gravado e lido no Postgres) |
| `aula-3.3` | Estado ao final da aula 3.3 (publicar a imagem): o `ci.yml` dispara também em `push` de tags `v*`; um job `imagem`, com `needs: testes` e só em `push` na `main` ou de tag `v*` (nunca em *pull request*), constrói a imagem com `APP_VERSION` igual ao SHA curto do commit e a publica no GHCR (`ghcr.io/OWNER/mural-da-turma`, login com o `GITHUB_TOKEN` e `permissions: packages: write` só nesse job) e, se o segredo `DOCKERHUB_USERNAME` existir, também no DockerHub (`DOCKERHUB_TOKEN`); tags `sha-<7 caracteres>` e `latest` só na `main` e a versão (`1.2.3`, `1.2`) ao enviar a tag Git `v1.2.3` (o run da tag não reenvia a `sha-<7>`); cache de camadas `type=gha`. Nenhuma credencial no arquivo |
| `aula-3.4` | Estado ao final da aula 3.4 (qualidade e segurança no pipeline): `ruff.toml` (regras padrão do ruff, mais `I` e `UP`; a `BLE001` desligada só no `app/main.py`, onde o `except Exception` é intencional) e `ruff==0.17.8` no `requirements-dev.txt`; o `ci.yml` ganha os jobs `lint` (ruff, com anotações) e `workflows` (actionlint 1.7.12 em contêiner), dos quais o `testes` passa a depender; `permissions: {}` no workflow e só o necessário por job; `persist-credentials: false` nos checkouts; no job `imagem`, build com `load: true`, varredura com o Trivy 0.77.0 (`docker save` + `--input`, sem o socket do Docker), relatório completo como artefato e política que barra CVEs `CRITICAL` com correção, antes dos logins e da publicação; `.github/dependabot.yml` para `pip`, `docker` e `github-actions` (semanal). O app não muda |

Novas tags surgem conforme as aulas são escritas. Aulas sem mudança de código apontam para o mesmo commit da aula anterior.

## Branch `commit-ruim`: um commit que quebra um teste

A branch `commit-ruim` tem **um** commit sobre a `aula-3.2` (`refactor: lê a versão da variável VERSION`) que faz o `/version` ignorar o `APP_VERSION`; o teste `test_version_le_a_variavel_de_ambiente` falha. É material da aula 3.2: aplica-se o commit numa branch de teste para ver o pipeline ficar vermelho. Nunca integrá-lo na `main` nem na `gabarito`.

```bash
git fetch origin commit-ruim:commit-ruim   # cria a branch local (o remoto pode se chamar curso)
git switch -c teste-ruim                   # branch de teste, a partir do trabalho atual
git cherry-pick commit-ruim                # aplica o commit ruim
```

```bash
git tag --list                         # ver todas
git checkout aula-2.4                  # só olhar (HEAD solto)
git switch -c minha-aula-2.4 aula-2.4  # trabalhar a partir dela
git diff inicio aula-2.4               # ver o que a aula acrescentou
```
