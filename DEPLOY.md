# Деплой на VPS (Ubuntu 24.04, без Docker)

Инструкция разворачивает бота в собственной папке и под собственным системным
пользователем — изолированно от других ботов на том же сервере (например,
если у тебя уже есть `/opt/kino-bot` под пользователем `kino`, этот бот их не
трогает и работает независимо).

Бот запускается как `systemd`-сервис: стартует автоматически при перезагрузке
сервера и перезапускается сам при падении — работает без твоего компьютера.

## 1. Системные зависимости

```bash
sudo apt update
sudo apt install -y python3.12-venv python3-pip ffmpeg git
```

`python3.12-venv` нужен отдельно — Ubuntu не включает модуль `venv` в базовый
пакет Python.

## 2. Отдельный пользователь и папка

```bash
sudo useradd --system --shell /usr/sbin/nologin --create-home --home-dir /opt/roundary roundary
```

Это создаёт системного пользователя `roundary` (без возможности интерактивного
входа) с домашней папкой `/opt/roundary` — параллельно и независимо от
`/opt/kino-bot`/`kino`.

## 3. Клонирование и зависимости

```bash
sudo -u roundary git clone https://github.com/Daut-cpu/roundary.git /opt/roundary/app
cd /opt/roundary/app
sudo -u roundary python3.12 -m venv .venv
sudo -u roundary .venv/bin/pip install -r requirements.txt
```

## 4. Конфигурация (токен, куки)

```bash
sudo -u roundary cp .env.example .env
sudo -u roundary nano .env
# впиши BOT_TOKEN=<токен от @BotFather>

sudo chmod 600 /opt/roundary/app/.env
```

Если нужна авторизация для Instagram/Facebook (см. README) — положи
`cookies.txt` туда же и тоже закрой права:

```bash
sudo chmod 600 /opt/roundary/app/cookies.txt   # если используешь
```

`chmod 600` — файл читает только владелец (`roundary`), остальные
пользователи сервера (включая `kino`) доступа к токену/кукам не получат.

## 5. systemd-сервис

Создай `/etc/systemd/system/roundary-bot.service`:

```ini
[Unit]
Description=Roundary Telegram bot (video note + link downloader)
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=roundary
Group=roundary
WorkingDirectory=/opt/roundary/app
ExecStart=/opt/roundary/app/.venv/bin/python /opt/roundary/app/bot.py
Restart=on-failure
RestartSec=5
NoNewPrivileges=true
PrivateTmp=true

[Install]
WantedBy=multi-user.target
```

Применить и запустить:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now roundary-bot
sudo systemctl status roundary-bot
```

`enable --now` — одновременно запускает сейчас и включает автозапуск при
перезагрузке сервера.

## 6. Логи

```bash
sudo journalctl -u roundary-bot -f
```

(`Ctrl+C` — выйти из просмотра, сам сервис при этом продолжает работать).

## 7. Обновление бота (новая версия кода)

```bash
cd /opt/roundary/app
sudo -u roundary git pull
sudo -u roundary .venv/bin/pip install -r requirements.txt
sudo systemctl restart roundary-bot
```

## 8. Остановка/перезапуск вручную

```bash
sudo systemctl stop roundary-bot
sudo systemctl restart roundary-bot
```
