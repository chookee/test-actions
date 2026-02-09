# AutoDeploy — VPe04. Кейс 1

Автодеплой Flask API с GitHub Actions, Docker и GitFlow.

## Дерево файлов

```
.
├── app.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── frontend/
│   ├── index.html
│   └── nginx.conf
├── .github/
│   └── workflows/
│       └── deploy.yml
└── README.md
```

## Локальный запуск Flask

```bash
pip install -r requirements.txt
python app.py
```

Приложение запустится на `http://localhost:5000`.

## Запуск через Docker Compose

```bash
docker compose up -d
```

- Backend: порт 5000  
- Frontend (Nginx): порт 8080  

### Проверка curl

```bash
curl http://localhost:8080/api/health
curl http://localhost:8080/api/info
curl http://localhost:8080/api/multiply/10/5
curl http://localhost:8080/api/divide/20/4
```

Через браузер: `http://localhost:8080` — страница с fetch к `/api/health` и `/api/info`.

---

## GitHub Actions: CI и деплой

### При push в main

- Выполняется **только** job `build`: сборка Docker-образа и push в GHCR (`ghcr.io/<owner>/<repo>:latest`).
- Job `deploy` **не выполняется** (пропускается).

### Ручной запуск деплоя

1. Перейдите в **Actions** → выберите workflow **build-and-deploy**.
2. Нажмите **Run workflow**.
3. Включите чекбокс **Запустить деплой на VPS** (`do_deploy: true`).
4. Нажмите **Run workflow**.

Deploy выполнится только при `do_deploy = true`. Перед этим убедитесь, что VPS подготовлен и добавлены Secrets (см. ниже).

---

## GitHub Secrets

Добавьте в **Settings → Secrets and variables → Actions**:

| Секрет   | Описание                         |
|----------|----------------------------------|
| `HOST`   | IP или hostname VPS (например `1.2.3.4`) |
| `USERNAME` | SSH-пользователь на VPS (например `root`) |
| `SSHKEY` | Приватный SSH-ключ полностью (включая `-----BEGIN ...-----` и `-----END ...-----`) |
| `PORT`   | SSH-порт (например `22`)         |

---

## Подготовка VPS для деплоя

Пока сервер не готов, деплой выключен по умолчанию. Когда будете настраивать VPS вручную:

### 1. Установить Docker и Docker Compose

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install -y docker.io docker-compose-plugin
sudo systemctl enable docker
sudo systemctl start docker
sudo usermod -aG docker $USER
# Выйдите и зайдите снова, чтобы группа docker применилась
```

### 2. Создать папку проекта

Вариант A — используйте `/opt/autodeploy` (соответствует workflow):

```bash
sudo mkdir -p /opt/autodeploy
sudo chown $USER:$USER /opt/autodeploy
cd /opt/autodeploy
```

Вариант B — используйте домашнюю директорию (например `/root/autodeploy`):

```bash
mkdir -p ~/autodeploy
cd ~/autodeploy
```

Workflow копирует `docker-compose.yml` и `frontend/` в `/opt/autodeploy`. Если хотите другой путь — измените `target` в `.github/workflows/deploy.yml` и параметр `script` в job deploy.

### 3. SSH-ключ для GitHub Actions

На своей машине (или в отдельном месте):

```bash
ssh-keygen -t ed25519 -C "github-actions-deploy" -f deploy_key -N ""
```

- `deploy_key` — приватный ключ (содержимое добавить в Secrets как `SSHKEY`)
- `deploy_key.pub` — публичный ключ

На VPS добавьте публичный ключ в `~/.ssh/authorized_keys` пользователя, который указан в Secret `USERNAME`:

```bash
# На VPS
mkdir -p ~/.ssh
echo "содержимое deploy_key.pub" >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
```

Не вставляйте реальные ключи в README или код — только в GitHub Secrets.

### 4. Добавить Secrets в GitHub

После настройки VPS добавьте в репозитории **Settings → Secrets and variables → Actions**:

- `HOST` — IP или hostname вашего VPS
- `USERNAME` — SSH-пользователь (например `root`)
- `SSHKEY` — полное содержимое файла `deploy_key`
- `PORT` — SSH-порт (обычно `22`)

### 5. Запустить деплой

После добавления Secrets выполните ручной запуск workflow с `do_deploy = true` (см. раздел «Ручной запуск деплоя» выше).

---

## GitFlow

1. Создайте feature-ветку: `git checkout -b feature/my-feature`
2. Коммиты и push
3. Откройте **Pull Request** в `main`
4. После ревью — **merge** в `main`
5. При push в `main` запускается **build** (сборка и push в GHCR). Deploy выполняется только при ручном запуске с `do_deploy = true`.

---

## Эндпоинты API

| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/` | message, timestamp, pythonversion, platform, containerid, environment |
| GET | `/health` | status, timestamp |
| GET | `/info` | pythonversion, platform, architecture, processor, hostname, workingdirectory, user |
| GET | `/multiply/<a>/<b>` | result = a * b |
| GET | `/divide/<a>/<b>` | result = a / b (при b=0 → 400, error) |
