# 🐍 بازی مار | Snake Game

یک بازی کلاسیک مار با رابط گرافیکی ساخته‌شده با Python و Tkinter.

## امکانات
- طراحی تیره و مدرن
- شروع بازی با کلید `Enter`
- شروع دوباره بعد از باخت با `Enter`
- کنترل مار با کلیدهای جهت‌دار کیبورد
- کنترل جایگزین با کلیدهای `W`، `A`، `S` و `D`
- جلوگیری از برگشت مستقیم مار به سمت بدن خودش
- افزایش امتیاز با خوردن غذا
- افزایش تدریجی سرعت بازی
- نمایش امتیاز و بهترین امتیاز در طول اجرای برنامه

## پیش‌نیاز
- Python 3
- کتابخانه Tkinter (معمولاً همراه نصب Python در ویندوز وجود دارد)

نیازی به نصب پکیج خارجی با `pip` نیست.

## اجرا در ویندوز

1. فایل ZIP را از حالت فشرده خارج کن.
2. وارد پوشه `snake_game_github` شو.
3. روی فایل `run_game.bat` دوبار کلیک کن.

یا در ترمینال VS Code، داخل پوشه پروژه اجرا کن:

```bash
py -3 main.py
```

اگر دستور بالا کار نکرد:

```bash
python main.py
```

## کنترل‌ها

| کلید | عملکرد |
|---|---|
| `Enter` | شروع بازی / شروع دوباره بعد از باخت |
| `↑` | حرکت به بالا |
| `↓` | حرکت به پایین |
| `←` | حرکت به چپ |
| `→` | حرکت به راست |
| `W A S D` | کنترل جایگزین |

## انتشار پروژه در GitHub

### ۱. ساخت مخزن
1. وارد [GitHub](https://github.com) شو و وارد حساب خودت شو.
2. روی علامت `+` و سپس `New repository` کلیک کن.
3. نام مخزن را مثلاً `python-snake-game` بگذار.
4. حالت `Public` یا `Private` را انتخاب کن.
5. روی `Create repository` بزن.

### ۲. ارسال پروژه با ترمینال VS Code
ترمینال را در پوشه پروژه باز کن و دستورات زیر را به‌ترتیب اجرا کن:

```bash
git init
git add .
git commit -m "Initial commit: Python Snake Game"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/python-snake-game.git
git push -u origin main
```

به‌جای `YOUR-USERNAME` نام کاربری GitHub خودت را قرار بده.

اگر قبلاً برای این پوشه remote تعریف کرده‌ای، قبل از `git remote add` دستور زیر را بررسی کن:

```bash
git remote -v
```

اگر آدرس اشتباه بود، آن را اصلاح کن:

```bash
git remote set-url origin https://github.com/YOUR-USERNAME/python-snake-game.git
```

## ساختار پروژه

```text
snake_game_github/
├── main.py
├── run_game.bat
├── README.md
└── .gitignore
```

## مجوز استفاده
این پروژه با مجوز MIT منتشر شده است. متن مجوز در فایل `LICENSE` قرار دارد.
