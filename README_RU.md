<div align="center">
  <img src="assets/banner.png" alt="Syntax Userbot" width="100%">
  <h1>Syntax Userbot</h1>
  <p>юзербот для Telegram: форк Heroku Userbot от Codrago на базе Hikka</p>
  <p>
    <a href="https://github.com/qeskabeep/syntax/stargazers"><img src="https://img.shields.io/github/stars/qeskabeep/syntax?style=flat-square&labelColor=14110d&color=b9a687" alt="Stars"></a>
    <a href="https://github.com/qeskabeep/syntax/blob/main/LICENSE"><img src="https://img.shields.io/github/license/qeskabeep/syntax?style=flat-square&labelColor=14110d&color=b9a687" alt="License"></a>
    <a href="https://github.com/qeskabeep/syntax/blob/main/README.md"><img src="https://img.shields.io/badge/lang-en-14110d?style=flat-square" alt="En"></a>
    <a href="https://github.com/qeskabeep/syntax/blob/main/README_RU.md"><img src="https://img.shields.io/badge/lang-ru-14110d?style=flat-square" alt="Ru"></a>
  </p>
</div>

> **Syntax** — это [Heroku Userbot](https://github.com/Heroku-userbot/Heroku) (автор [Codrago](https://github.com/coddrago)) с новым именем и оформлением. Ядро и модули те же. Брендовые премиум-эмодзи заменены на звёздочку из пака Syntax, а все картинки и ссылки ведут в этот репозиторий.

---

## ⚠️ Уведомление о безопасности

> Важное предупреждение о безопасности  
> Хотя Syntax реализует расширенные меры безопасности, установка модулей от ненадежных разработчиков все еще может нанести вред вашему серверу/аккаунту.
> 
> Рекомендации:
> - ✅ Загружайте модули исключительно из официальных репозиториев или от доверенных разработчиков
> - ❌ НЕ устанавливайте модули, если не уверены в их безопасности
> - ⚠️ Будьте осторожны с неизвестными командами (.terminal, .eval, .ecpp и т.д.)

---
## 🚀 Установка

### Альтернатива: универсальный установщик (Linux, WSL, UserLAnd)
Способ установки одной командой, основной остаётся пошаговая инструкция ниже.
Он ставит зависимости, создаёт виртуальное окружение (`.venv`) и запускает Syntax. Та же команда при повторном запуске просто запустит уже установленный Syntax.

```bash
curl -fsSL https://raw.githubusercontent.com/qeskabeep/syntax/main/install.sh | bash
```

> - Для root-пользователей добавьте `-s -- --root` (`... | bash -s -- --root`)
> - `SYNTAX_FORCE_INSTALL=1` принудительно запускает переустановку

### VPS/VDS
> **Примечание для пользователей VPS/VDS:**  
> Добавьте `--root` для пользователей root (чтобы избежать ввода force_insecure)

<details>
  <summary><b>Ubuntu / Debian</b></summary>

  ```bash
  sudo apt update && sudo apt install git python3 -y && \
  git clone https://github.com/qeskabeep/syntax && \
  cd syntax && \
  python3 -m venv .venv && \
  source .venv/bin/activate && \
  pip install -r requirements.txt && \
  python3 -m syntax
  ```
</details>

<details>
<summary><b>Fedora</b></summary>
  
  ```bash
  sudo dnf update -y && sudo dnf install git python3 -y && \
  git clone https://github.com/qeskabeep/syntax && \
  cd syntax && \
  python3 -m venv .venv && \
  source .venv/bin/activate && \
  python3 -m pip install -r requirements.txt && \
  python3 -m syntax
  ```
</details>

<details>
<summary><b>Arch Linux</b></summary>
  
```bash
sudo pacman -Syu --noconfirm && sudo pacman -S git python --noconfirm --needed && \
git clone https://github.com/qeskabeep/syntax && \
cd syntax && \
python3 -m venv .venv && \
source .venv/bin/activate && \
python3 -m pip install -r requirements.txt && \
python3 -m syntax
```
</details>



### Другие
<details>
  <summary><b>WSL(Windows)</b></summary>

  > **⚠️ ВНИМАНИЕ: Может быть нестабильно!**

1. **Скачайте WSL.** Для этого откройте PowerShell с правами администратора и введите в консоль
```powershell
wsl --install -d Ubuntu-22.04
```

> *⚠️Для установки требуется Windows 10 сборки 2004 или Windows 11 любой версии и ПК с поддержкой виртуализации.*
> *Для установки на более ранние ОС, пожалуйста, обратитесь к этой [странице](https://learn.microsoft.com/ru-ru/windows/wsl/install-manual).*

2. **Перезагрузите ПК и запустите программу Ubuntu 22.04.x**
3. **Введите эту команду (ПКМ):**
```bash
curl -Ss https://bootstrap.pypa.io/get-pip.py | python3
```
> *⚠️ Если появятся желтые предупреждения, введите export PATH="/home/username/.local/bin:$PATH", заменив /home/username/.local/bin путем, указанным в сообщении*

4. **Введите эту команду (ПКМ):**
```bash
clear && git clone https://github.com/qeskabeep/syntax && cd syntax && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && python3 -m syntax
```
> **🔗Как получить API_ID и API_HASH?:** [Видео](https://youtu.be/DcqDA249Lhg?t=24)
  
</details>

<details>
  <summary><b>Phone(Userland)</b></summary>
  
 1. <b>Установите UserLAnd по</b> <a href="https://play.google.com/store/apps/details?id=tech.ula">ссылке</a>
2. <b>Откройте его, выберите Ubuntu —> Minimal —> Terminal</b>
3. <b>Дождитесь установки дистрибутива, можете заварить чай</b>
4. <b>После успешной установки перед вами откроется терминал, введите туда:</b>
```bash
sudo apt update ; sudo apt upgrade -y ; sudo apt install -y python3 python3-venv git ; git clone https://github.com/qeskabeep/syntax ; cd syntax ; python3 -m venv venv ; source venv/bin/activate ; python3 -m syntax
```
5. <b>В конце установки появится ссылка, перейдите по ней и введите данные своей учетной записи для входа.</b>
> Вуаля! Вы установили Syntax на UserLAnd.
</details>

### Официальные хосты
<details>
<summary><b>🌘 HikkaHost</b></summary>
  
 1. Перейдите в [@hikkahost_bot](https://.me/hikkahost_bot)
2. Нажмите "Установить"
3. Выберите "✦ Syntax"
И продолжайте установку.

> **После этого вы получите ссылку, откройте ее и войдите в свою учетную запись.**

</details>



## Дополнительные функции

<details>
  <summary><b>🔒 Автоматическое резервное копирование базы данных</b></summary>
  <img src="https://user-images.githubusercontent.com/36935426/202905566-964d2904-f3ce-4a14-8f05-0e7840e1b306.png" width="400">
</details>

<details>
  <summary><b>👋 Приветственные экраны установки</b></summary>
  <img src="https://user-images.githubusercontent.com/36935426/202905720-6319993b-697c-4b09-a194-209c110c79fd.png" width="300">
  <img src="https://user-images.githubusercontent.com/36935426/202905746-2a511129-0208-4581-bb27-7539bd7b53c9.png" width="300">
</details>

---

## ✨ Ключевые особенности и улучшения

| Особенность | Описание |
|-------------|------------|
| 🆕 Последний слой Telegram | Поддержка форумов и новейших функций Telegram |
| 🔒 Повышенная безопасность | Нативное кэширование сущностей и целевые правила безопасности |
| 🎨 Улучшения UI/UX | Современный интерфейс и пользовательский опыт |
| 📦 Основные модули | Улучшенный и новый основной функционал |
| ⏱️ Быстрое исправление ошибок | Более быстрое решение, чем у FTG/GeekTG |
| 🔄 Обратная совместимость | Работает с модулями FTG, GeekTG и Hikka |
| ▶️ Инлайн-элементы | Поддержка форм, галерей и списков |

---

## 📋 Требования

- Python 3.10+
- Учетные данные API из [Telegram Apps](https://my.telegram.org/apps)

---

## 📚 Документация

| Раздел | Ссылка |
|------|------|
| Репозиторий и вопросы | [github.com/qeskabeep/syntax](https://github.com/qeskabeep/syntax) |
| Ошибки и идеи | [Issues](https://github.com/qeskabeep/syntax/issues) |
| Эмодзи | [`assets/emoji`](assets/emoji) (15 брендовых + 8 для топиков, `tools/make_emoji.py`) |
