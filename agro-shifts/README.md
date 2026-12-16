# АгроСмены

Веб-приложение для поиска сменной работы в сельском хозяйстве. В текущей версии доступны каталог, поиск по названию работы или хозяйства, фильтры по населённому пункту, виду работ и дате, а также карточка смены. Django хранит смены в SQLite, а React получает данные через Django REST Framework.

## Запуск на Windows

Понадобятся Python 3.13 и Node.js 24 с npm. Откройте PowerShell в папке `agro-shifts`, где находятся `backend` и `frontend`.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
Copy-Item backend/.env.example backend/.env
.\.venv\Scripts\python.exe -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Скопируйте сгенерированный ключ в `backend/.env` после `DJANGO_SECRET_KEY=`. Затем примените миграции, загрузите демонстрационные смены и запустите сервер.

```powershell
.\.venv\Scripts\python.exe backend/manage.py migrate
.\.venv\Scripts\python.exe backend/manage.py seed_demo
.\.venv\Scripts\python.exe backend/manage.py runserver
```

Во втором окне PowerShell запустите React из той же папки.

```powershell
cd frontend
npm.cmd ci --registry=https://registry.npmjs.org
npm.cmd run dev
```

Откройте [каталог смен](http://localhost:5173). В каталоге появятся шесть демонстрационных смен. Чтобы увидеть ближайшие даты при следующем запуске, выполните `seed_demo` ещё раз. Для оформления интерфейса браузер использует установленный шрифт [Aptos](https://www.microsoft.com/en-us/download/details.aspx?id=106087), а при его отсутствии системный шрифт.

## API

| Запрос | Результат |
| --- | --- |
| `GET /api/health/` | Проверка связи с SQLite |
| `GET /api/shifts/` | Каталог и доступные значения фильтров |
| `GET /api/shifts/<id>/` | Карточка опубликованной предстоящей смены |

Каталог принимает параметры `q`, `locality`, `type` и `date` в формате `ГГГГ-ММ-ДД`. Для локального запуска Vite направляет запросы `/api/` на Django по адресу `http://127.0.0.1:8000`.

Скриншоты интерфейса есть в [«Отчёте за декабрь»](../docs/отчет%20за%20декабрь.md).
