# دليل رفع AbdoQuiz على سيرفر VPS وربطه بـ Cloudflare

هذا الدليل مخصص لسيرفر Ubuntu VPS (`135.126.199.130`).

---

## قبل البدء: تجهيز ملف `.env` وقاعدة البيانات

1. **ملف `.env` غير مرفوع على GitHub** لحماية مفاتيحك (مُدرج في `.gitignore`).
2. تأكد من القيم التالية داخل `.env` على السيرفر:
   - `ADMIN_USERNAME` و `ADMIN_PASSWORD`: كانتا مخفيتين في صورة Vercel — انسخ القيم الحقيقية وضَعها بدلاً من الـ placeholders.
   - `MONGO_URI`: كان الرابط مقصوصاً في الصورة بعد `mongodb.ne` — تأكد من مطابقة نهاية الرابط مع رابط MongoDB Atlas الكامل (أو Vercel).
   - `GROQ_API_KEY` و `GEMINI_API_KEY`: تم تجهيزهما من الصورة.
3. **MongoDB Atlas Network Access**:
   - من لوحة MongoDB Atlas → `Network Access` تأكد من السماح بالاتصال من عنوان السيرفر `135.126.199.130` (أو `0.0.0.0/0`).

---

## الطريقة الأولى (المُوصى بها): Docker Compose + Cloudflare Tunnel

هذه الطريقة لا تحتاج لفتح بورتات `80` أو `443` على السيرفر، وتعطيك HTTPS تلقائي عبر Cloudflare.

### 1. تثبيت Docker على الـ VPS (لو غير مثبت)
```bash
sudo apt-get update
sudo apt-get install -y docker.io docker-compose-plugin git
sudo systemctl enable --now docker
```

### 2. سحب المشروع وتجهيز ملف `.env`
```bash
sudo mkdir -p /opt/abdoquiz
sudo chown "$USER":"$USER" /opt/abdoquiz
git clone https://github.com/Abdohamdy6/abdoquiz.git /opt/abdoquiz
cd /opt/abdoquiz
cp .env.example .env
nano .env
```
*(أو ارفع ملف `.env` الجاهز من جهازك عبر `scp .env USER@135.126.199.130:/opt/abdoquiz/.env` ثم عدّل بيانات الأدمن والـ `MONGO_URI` والـ `CLOUDFLARE_TUNNEL_TOKEN`.)*

### 3. إنشاء Cloudflare Tunnel
1. افتح [Cloudflare Zero Trust Dashboard](https://one.dash.cloudflare.com/) → **Networks** → **Tunnels**.
2. اضغط **Create a tunnel** → اختر **Cloudflared** → سمِّ النفق (مثلاً `abdoquiz`).
3. انسخ الـ **Tunnel Token** وضعه في ملف `.env`:
   ```env
   CLOUDFLARE_TUNNEL_TOKEN=eyJ...
   ```
4. من تبويب **Published application routes** (أو **Public Hostname**) أضف رابط موقعك:
   - **Subdomain / Domain**: الدومين الخاص بك (مثلاً `quiz.yourdomain.com` أو الدومين الرئيسي).
   - **Service Type**: `HTTP`
   - **URL**: `web:5000`
   - اضغط **Save**.

> **ملاحظة:** اترك `PORT=5000` كما هو داخل `.env` عند استخدام Docker Compose؛ لو غيّرته حدّث الـ `ports` والـ `HEALTHCHECK` في `docker-compose.yml` و `Dockerfile`.

### 4. تشغيل المشروع
```bash
cd /opt/abdoquiz
docker compose --profile tunnel up -d --build
```

### 5. التحقق من التشغيل
```bash
docker compose --profile tunnel ps
docker compose logs -f cloudflared
curl http://127.0.0.1:5000/health
```
يجب أن يرجع `{"status":"ok"}` وأن يظهر النفق **Healthy** في لوحة Cloudflare.

---

## الطريقة الثانية (بديلة): Cloudflare DNS Proxy + Nginx

لو كنت تفضل ربط الدومين مباشرة بالـ IP عبر Nginx:

### 1. إعداد DNS و SSL في Cloudflare
- أضف سجل **A**:
  - **Name**: `@` (أو الـ subdomain)
  - **IPv4 address**: `135.126.199.130`
  - **Proxy status**: **Proxied** (السحابة البرتقالية)
- من **SSL/TLS → Overview** اختر **Full (strict)**.

### 2. إعداد Nginx
```bash
sudo apt-get update && sudo apt-get install -y nginx
sudo cp /opt/abdoquiz/deploy/nginx-cloudflare.conf /etc/nginx/sites-available/abdoquiz
sudo nano /etc/nginx/sites-available/abdoquiz   # استبدل yourdomain.com بدومينك
sudo ln -s /etc/nginx/sites-available/abdoquiz /etc/nginx/sites-enabled/abdoquiz
sudo nginx -t && sudo systemctl reload nginx
```
فعّل HTTPS على Nginx باستخدام **Cloudflare Origin Certificate** أو `sudo certbot --nginx -d yourdomain.com`.

### 3. تشغيل التطبيق (اختر واحداً)

#### أ) باستخدام Docker (بدون Tunnel):
```bash
cd /opt/abdoquiz
docker compose up -d --build
```

#### ب) مباشرة باستخدام Python venv + `systemd`:
```bash
cd /opt/abdoquiz
sudo apt-get install -y python3-venv
python3 -m venv venv
./venv/bin/pip install --upgrade pip
./venv/bin/pip install -r requirements.txt

sudo cp /opt/abdoquiz/deploy/abdoquiz.service /etc/systemd/system/abdoquiz.service
sudo nano /etc/systemd/system/abdoquiz.service   # تأكد من قيمة User= إذا لم تكن ubuntu
sudo systemctl daemon-reload
sudo systemctl enable --now abdoquiz
sudo systemctl status abdoquiz
```

---

## تحديث الموقع بعد رفع تعديلات جديدة على GitHub

- **Docker + Tunnel:**
  ```bash
  cd /opt/abdoquiz
  git pull origin main
  docker compose --profile tunnel up -d --build
  ```
- **Docker فقط:**
  ```bash
  cd /opt/abdoquiz
  git pull origin main
  docker compose up -d --build
  ```
- **`systemd`:**
  ```bash
  cd /opt/abdoquiz
  git pull origin main
  ./venv/bin/pip install -r requirements.txt
  sudo systemctl restart abdoquiz
  ```

---

## ملاحظة عن `preload_app = False`
تم ضبط `preload_app = False` داخل `gunicorn.conf.py` لأن `PyMongo` (`MongoClient`) غير آمن مع الـ fork؛ كل worker يفتح اتصاله الخاص بعد التشغيل لتجنب أخطاء أو تجمّد قاعدة البيانات.
