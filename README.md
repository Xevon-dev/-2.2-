# ПР №2.2: Основи маршрутизації та обробки запитів у Django

Невеликий Django-застосунок демонструє маршрутизацію, GET-параметри, POST-запити та компресію тексту.

## Запуск

Потрібен Python 3.10 або новіший.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py runserver
```

Сервер буде доступний за адресою `http://127.0.0.1:8000/`. Для production задайте власний `DJANGO_SECRET_KEY`; значення за замовчуванням призначене лише для локального запуску.

## Маршрути

### Привітання з параметрами в URL

`GET /hello/<name>/<year>/` приймає ім'я та рік народження в шляху. Вік обчислюється як поточний рік мінус рік народження.

```text
http://127.0.0.1:8000/hello/Олена/2000/
```

Відповідь: `Hello Олена! Тобі 26 років.` (вік відповідає року запуску).

### Привітання з GET-параметрами

`GET /hello2/?name=...&year=...` приймає ті самі дані в query string. Якщо параметри відсутні, використовуються `name=Світ` і рік народження, що дає вік 18 років.

```text
curl "http://127.0.0.1:8000/hello2/?name=Іван&year=2000"
curl "http://127.0.0.1:8000/hello2/"
```

### Привітання з POST-тіла

`POST /hello3/` приймає form-urlencoded або JSON (`name` і `year`) у тілі запиту. Цей маршрут навмисно позначено `@csrf_exempt` відповідно до завдання; у production використовуйте захист CSRF замість цього винятку.

```powershell
curl.exe -X POST http://127.0.0.1:8000/hello3/ `
  -H "Content-Type: application/json" `
  -d "{\"name\":\"Марія\",\"year\":2000}"
```

Або надішліть форму:

```powershell
curl.exe -X POST http://127.0.0.1:8000/hello3/ `
  -H "Content-Type: application/x-www-form-urlencoded" `
  --data-urlencode "name=Марія" --data-urlencode "year=2000"
```

### Компресія та декомпресія

`GET /comp/?text=...` стискає UTF-8 текст алгоритмом zlib і повертає JSON із URL-safe Base64 токеном у полі `data`. Передайте цей токен параметром `data` до `GET /decomp/`, щоб отримати початковий текст. Такий спосіб не вимагає передавати довгі дані в шляху.

```powershell
$result = Invoke-RestMethod -Uri "http://127.0.0.1:8000/comp/?text=Привіт%2C%20світе"
$token = [uri]::EscapeDataString($result.data)
Invoke-RestMethod -Uri "http://127.0.0.1:8000/decomp/?data=$token"
```

Результат `comp` має вигляд `{"text":"...","data":"..."}`, а `decomp` — `{"text":"початковий текст"}`. Обидва маршрути обмежують текст одним мегабайтом; помилкові параметри повертають JSON з описом помилки.

## Тести

```powershell
python manage.py test
```
