# Деплой на VPS (Ubuntu 24.04, без Docker)

Подробная, по шагам инструкция — рассчитана на то, что ты впервые
настраиваешь такой сервер. Бот будет жить в собственной папке и под
собственным системным пользователем — изолированно от других ботов на том
же сервере (например, если у тебя уже есть `/opt/kino-bot` под пользователем
`kino`, этот бот их не трогает и работает независимо).

Бот запускается как `systemd`-сервис: стартует автоматически при
перезагрузке сервера и перезапускается сам при падении — работает без
твоего компьютера.

## 0. Что у тебя должно быть на руках

После оплаты VPS хостинг (например, AdminVPS) присылает на почту:
- **IP-адрес сервера** (четыре числа через точку, например `185.1.2.3`)
- **Логин** — почти всегда `root`
- **Пароль** (или приватный SSH-ключ, если выбирал такой способ при заказе)

Если письма нет или данные не пришли — это вопрос к поддержке хостинга
(«Связь с нами» в их личном кабинете), не ко мне.

## 1. Первое подключение по SSH

На Mac открой **Terminal** и выполни (замени IP на свой):

```bash
ssh root@185.1.2.3
```

Первый раз терминал спросит что-то вроде:
```
The authenticity of host '185.1.2.3' can't be established... Are you sure you want to continue connecting (yes/no)?
```
Пиши `yes` и жми Enter — это нормально, так подтверждается, что ты
доверяешь этому серверу при первом подключении.

Дальше попросит пароль — вставь тот, что прислал хостинг (при вводе пароля в
терминале символы **не отображаются вообще**, даже точками — это нормально,
просто вставь и нажми Enter).

Если всё верно — увидишь приглашение вида `root@имя-сервера:~#`. Это
значит, ты подключился и работаешь прямо на сервере.

## 2. Первым делом после входа

Смени пароль root на свой (хостинговый пароль из письма лучше не оставлять
надолго):

```bash
passwd
```
Спросит новый пароль дважды.

Обнови систему:

```bash
apt update && apt upgrade -y
```

Это может занять пару минут — дождись, пока вернётся приглашение `#`.

## 3. Системные зависимости

```bash
apt install -y python3.12-venv python3-pip ffmpeg git
```

Что это такое:
- `python3.12-venv` — модуль для изолированных Python-окружений (нужен
  отдельно, Ubuntu не включает его в базовый `python3`)
- `ffmpeg` — им бот конвертирует видео в кружочек
- `git` — чтобы скачать код бота с GitHub

Проверь, что всё встало:
```bash
ffmpeg -version
git --version
python3.12 --version
```
Каждая команда должна вывести номер версии, а не `command not found`.

## 4. Отдельный пользователь и папка для бота

```bash
useradd --system --shell /usr/sbin/nologin --create-home --home-dir /opt/roundary roundary
```

Разбор команды:
- `useradd ... roundary` — создаёт нового системного пользователя с именем
  `roundary`
- `--shell /usr/sbin/nologin` — ему нельзя будет зайти интерактивно (это
  технический пользователь только для запуска бота, не для входа по SSH)
- `--create-home --home-dir /opt/roundary` — домашняя папка будет
  `/opt/roundary`, а не стандартная `/home/roundary`

Эта команда ничего не выводит, если всё прошло успешно. Проверить, что
пользователь появился:
```bash
id roundary
```
Должно показать что-то вроде `uid=999(roundary) gid=999(roundary) ...`.

## 5. Клонирование репозитория и зависимости Python

```bash
su - roundary -s /bin/bash -c "git clone https://github.com/Daut-cpu/roundary.git /opt/roundary/app"
cd /opt/roundary/app
su - roundary -s /bin/bash -c "cd /opt/roundary/app && python3.12 -m venv .venv"
su - roundary -s /bin/bash -c "cd /opt/roundary/app && .venv/bin/pip install -r requirements.txt"
```

(`su - roundary -s /bin/bash -c "..."` — выполнить команду от имени
пользователя `roundary`, а не `root`, чтобы все файлы бота ему и
принадлежали.)

Последняя команда выведет много строк установки пакетов (`aiogram`,
`yt-dlp` и т.д.) и в конце — что-то вроде `Successfully installed ...`.
Если видишь это — всё встало правильно.

## 6. Конфигурация (токен, куки)

```bash
cd /opt/roundary/app
cp .env.example .env
nano .env
```

Откроется текстовый редактор `nano` прямо в терминале. Там будет строка:
```
BOT_TOKEN=123456:your-telegram-bot-token
```

Поменяй `123456:your-telegram-bot-token` на свой реальный токен из
[@BotFather](https://t.me/BotFather) (`/mybots` → твой бот → **API Token**).

Сохранить и выйти из `nano`: **Ctrl+O** (сохранить), **Enter** (подтвердить
имя файла), **Ctrl+X** (выйти).

Закрой права на файл, чтобы его не мог прочитать никакой другой пользователь
сервера (включая `kino`, если он там есть):

```bash
chown roundary:roundary .env
chmod 600 .env
```

Если нужна авторизация для скачивания из Instagram/Facebook (см. основной
`README.md` — там подробно про экспорт `cookies.txt`) — положи файл туда же:

```bash
nano cookies.txt
# вставь содержимое экспортированного файла, сохрани (Ctrl+O, Enter, Ctrl+X)

chown roundary:roundary cookies.txt
chmod 600 cookies.txt
```

## 7. systemd-сервис — чтобы бот жил сам по себе

Создай файл сервиса:

```bash
nano /etc/systemd/system/roundary-bot.service
```

Вставь туда целиком (в `nano` можно вставить текст обычным Cmd+V, если
подключаешься через Terminal.app на Mac):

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
Environment="PATH=/opt/roundary/app/.venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
ExecStart=/opt/roundary/app/.venv/bin/python /opt/roundary/app/bot.py
Restart=on-failure
RestartSec=5
NoNewPrivileges=true
PrivateTmp=true

[Install]
WantedBy=multi-user.target
```

Сохрани и выйди (Ctrl+O, Enter, Ctrl+X).

Что означают основные строки:
- `User=roundary` — сервис работает от имени нашего технического
  пользователя, не от root (безопаснее)
- `WorkingDirectory` — откуда запускается бот (чтобы он нашёл `.env`,
  `cookies.txt` рядом с собой)
- `Environment="PATH=..."` — без этого бот не найдёт `yt-dlp`. `ffmpeg`
  стоит системно (через `apt`), а `yt-dlp` живёт только внутри venv
  (`.venv/bin/yt-dlp`), и эта папка не входит в PATH systemd-сервиса по
  умолчанию, даже если `ExecStart` указывает python из того же venv
- `ExecStart` — что именно запускать: python из нашего venv + `bot.py`
- `Restart=on-failure` / `RestartSec=5` — если бот упадёт с ошибкой,
  systemd подождёт 5 секунд и перезапустит его сам
- `WantedBy=multi-user.target` — часть автозапуска при загрузке сервера

Зарегистрировать сервис и запустить:

```bash
systemctl daemon-reload
systemctl enable --now roundary-bot
```

`enable --now` — одновременно: запустить прямо сейчас и включить
автозапуск при каждой перезагрузке сервера.

## 8. Проверка, что всё работает

```bash
systemctl status roundary-bot
```

Ищи зелёную надпись **active (running)**. Пример хорошего вывода:
```
● roundary-bot.service - Roundary Telegram bot (video note + link downloader)
     Loaded: loaded (/etc/systemd/system/roundary-bot.service; enabled; ...)
     Active: active (running) since ...
```

Если видишь **failed** или **inactive** — смотри логи (следующий пункт),
там будет видна причина (чаще всего — опечатка в токене).

Дальше просто напиши боту в Telegram `/start` — если появилось меню,
деплой завершён успешно.

(Выйти из экрана `status`, если он завис на весь экран — клавиша `q`.)

## 9. Логи

```bash
journalctl -u roundary-bot -f
```

Покажет живой поток логов — удобно, пока тестируешь бота после установки.
`Ctrl+C` — выйти из просмотра, сам сервис при этом продолжает работать.

Посмотреть только последние 50 строк без режима "вживую":
```bash
journalctl -u roundary-bot -n 50 --no-pager
```

## 10. Обновление бота (когда вышла новая версия кода)

```bash
cd /opt/roundary/app
su - roundary -s /bin/bash -c "cd /opt/roundary/app && git pull"
su - roundary -s /bin/bash -c "cd /opt/roundary/app && .venv/bin/pip install -r requirements.txt"
systemctl restart roundary-bot
```

## 11. Управление сервисом вручную

```bash
systemctl stop roundary-bot      # остановить
systemctl start roundary-bot     # запустить
systemctl restart roundary-bot   # перезапустить
systemctl disable roundary-bot   # убрать из автозапуска (сам сервис не трогает)
```

## 12. Частые проблемы

**Бот пишет «yt-dlp не установлен на сервере»**, хотя `pip install -r
requirements.txt` прошёл без ошибок — значит, в unit-файле нет строки
`Environment="PATH=..."` из раздела 7 (или ты правил unit-файл до её
появления в этой инструкции). Добавь эту строку, затем:
```bash
systemctl daemon-reload
systemctl restart roundary-bot
```

**`systemctl status` показывает `failed`** — смотри
`journalctl -u roundary-bot -n 50 --no-pager`, там будет конкретная ошибка
Python (чаще всего — неверный `BOT_TOKEN` в `.env`, см. раздел 6).

**Бот не отвечает, в логах тишина** — проверь, что сервер вообще достаёт
до `api.telegram.org`:
```bash
curl -I https://api.telegram.org
```
Если зависает/не отвечает — возможно, провайдер/дата-центр блокирует
Telegram в этой стране, тогда нужен другой дата-центр или VPN на сервере
(отдельная тема, не вопрос кода бота).

**Команды `su -u roundary` или `sudo -u roundary` требуют пароль** — ты,
скорее всего, уже вошёл не как `root`. Добавь `sudo` перед командой, или
залогинься заново как `root`.
