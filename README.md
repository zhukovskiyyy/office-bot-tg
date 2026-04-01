# Office Feedback Bot

Анонимный бот обратной связи для офиса. Сотрудники пишут предложения, жалобы, вопросы — администраторы получают сообщения с именем отправителя.

## Категории

- 💡 Предложение
- 😤 Жалоба
- ❓ Вопрос
- 🙏 Благодарность
- 🚀 Идея
- 🔧 Проблема
- 📝 Другое

## Деплой на Render.com

1. Форкни или залей этот репозиторий на GitHub
2. Зайди на [render.com](https://render.com) → New → Web Service → выбери репозиторий
3. Render сам подхватит `render.yaml`
4. В разделе **Environment** добавь переменные:
   - `BOT_TOKEN` — токен от @BotFather
   - `ADMIN_IDS` — ID администраторов через запятую, например: `123456789,987654321`

Узнать свой Telegram ID можно у [@userinfobot](https://t.me/userinfobot).

## Локальный запуск

```bash
pip install -r requirements.txt
BOT_TOKEN=ваш_токен ADMIN_IDS=123456789,987654321 python office_bot.py
```
