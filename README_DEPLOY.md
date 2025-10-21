# 🚀 Telegram Bot Deploy — Beget Hosting

## 1️⃣ Подключаемся по SSH
ssh yourlogin@yourdomain.ru

## 2️⃣ Клонируем или загружаем проект
mkdir -p ~/tattoo_bot && cd ~/tattoo_bot

## 3️⃣ Загружаем файлы
Загрузи файлы `.env`, `bot.py`, `requirements.txt`, `start.sh` через FTP или SFTP (например, FileZilla).

## 4️⃣ Устанавливаем Python окружение
python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

## 5️⃣ Проверяем переменные окружения
cat .env

## 6️⃣ Запускаем бота
bash start.sh

Если хочешь, чтобы бот работал постоянно:
nohup bash start.sh > bot.log 2>&1 &

## 7️⃣ Проверяем работу
tail -f bot.log

💡 **Совет:** если Beget обрывает сессию, используй `screen` или `tmux` для фонового запуска.
