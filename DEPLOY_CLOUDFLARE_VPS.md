# دليل تشغيل AbdoQuiz على Cloudflare Pages + VPS (بدون Tunnel)

هذه الطريقة تقسّم المشروع إلى جزأين متكاملين:
- **Cloudflare Pages (مجاني):** يعرض الواجهة (`HTML`) وكل ملفات `/static/` (~109 MB) بسرعة عالمية و HTTPS مجاني على رابط `*.pages.dev` (أو دومينك الخاص)، ويمرّر طلبات `/api/*` عبر **Pages Functions** (`functions/api/[[path]].js`) إلى الـ VPS.
- **سيرفر Ubuntu VPS (`135.126.199.130`):** يشغّل الباك-إند (`Flask + Gunicorn + MongoDB Atlas`) داخل Docker خلف Nginx.

> **قاعدة مهمة في Cloudflare Pages Functions:**
> Cloudflare لا تسمح لدالة `fetch()` بالاتصال بـ IP مباشر (`135.126.199.130` يرجع `Error 1003`) ولا ببورت غير قياسي (مثل `:5000`). يجب الاتصال بـ **اسم نطاق (hostname)** على بورت **`80`** أو **`443`**.
> - للتشغيل الفوري بدون تسجيل دومين: استخدم **`http://135-126-199-130.sslip.io`** (مربوط تلقائياً بـ IP السيرفر).
> - للتشفير الكامل (مُوصى به لاحقاً): استخدم دومين مجاني من **DuckDNS** (`yourname.duckdns.org`) مع شهادة **Certbot** على بورت `443` ثم غيّر `BACKEND_URL` إلى `https://yourname.duckdns.org`.

---

## الخطوة 1: تجهيز وتشغيل الباك-إند على الـ VPS (`135.126.199.130`)

### 1. ادخل SSH وثبّت Docker و Nginx و Git
```bash
ssh root@135.126.199.130
sudo apt-get update
sudo apt-get install -y docker.io docker-compose-plugin nginx git
sudo systemctl enable --now docker
```

### 2. اسحب المشروع واضبط الصلاحيات
```bash
sudo mkdir -p /opt/abdoquiz
sudo chown "$USER":"$USER" /opt/abdoquiz
git clone https://github.com/Abdohamdy6/abdoquiz.git /opt/abdoquiz
cd /opt/abdoquiz
sudo chown -R 1000:1000 /opt/abdoquiz/questions
```
*(الصلاحية `1000:1000` مطابقة للمستخدم `appuser` داخل الحاوية حتى يعمل رفع ونقل الأسئلة من لوحة الأدمن ويُحفظ على السيرفر مباشرة.)*

### 3. أنشئ ملف `.env` على الـ VPS
```bash
cp .env.example .env
nano .env
```
عدّل القيم التالية:
- `MONGO_URI`: ضع رابطك الكامل مع كلمة المرور الحقيقية مكان `<db_password>`:
  ```env
  MONGO_URI=mongodb+srv://hamdyquiz_db:<db_password>@cluster0.hygxdbx.mongodb.net/
  ```
- `GROQ_API_KEY` و `GEMINI_API_KEY`: ضع قيم مفاتيحك.
- `ADMIN_USERNAME` و `ADMIN_PASSWORD`: ضع بيانات الأدمن الحقيقية من Vercel.
- اترك `BIND_HOST=127.0.0.1` و `HOST_PORT=5000` و `PORT=5000` كما هي (لأن Nginx يستقبل على بورت `80` ويوجه للـ container داخلياً).

*(أو ارفع ملف `.env` المحلي الجاهز مباشرة من جهازك عبر `scp .env root@135.126.199.130:/opt/abdoquiz/.env` ثم عدّل `ADMIN_USERNAME` و `ADMIN_PASSWORD` فقط.)*

### 4. تأكد من صلاحية MongoDB Atlas
من لوحة **MongoDB Atlas → Network Access** تأكد من إضافة IP السيرفر `135.126.199.130` (أو `0.0.0.0/0`).

### 5. شغّل الباك-إند بـ Docker Compose
```bash
cd /opt/abdoquiz
docker compose up -d --build
docker compose ps
```

### 6. فعّل Nginx على بورت 80
```bash
sudo cp /opt/abdoquiz/deploy/nginx-cloudflare.conf /etc/nginx/sites-available/abdoquiz
sudo rm -f /etc/nginx/sites-enabled/default
sudo ln -sf /etc/nginx/sites-available/abdoquiz /etc/nginx/sites-enabled/abdoquiz
sudo nginx -t && sudo systemctl reload nginx
```

### 7. افتح بورتات 80 و 443 في الجدار الناري (لو `ufw` مفعّل)
```bash
sudo ufw status
# لو الحالة active شغّل:
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
```

### 8. اختبر الباك-إند
```bash
curl http://135-126-199-130.sslip.io/health
```
المفروض يرجع:
```json
{"status":"ok"}
```

---

## الخطوة 2: رفع الواجهة على Cloudflare Pages وربطها بالـ VPS

1. افتح لوحة Cloudflare → **Workers & Pages** → **Create** → تبويب **Pages** → **Connect to Git**.
2. اختر مستودع **`Abdohamdy6/abdoquiz`** وفرع **`main`**.
3. في إعدادات البناء (**Build configuration**):
   - **Framework preset:** `None`
   - **Build command:** `python3 scripts/build_pages.py`
   - **Build output directory:** `dist_pages`
4. قبل الحفظ، أضف متغيرات البيئة (**Environment variables**):
   - `SKIP_DEPENDENCY_INSTALL` = `true`  *(مهم حتى لا يحاول Pages تثبيت مكتبات الباك-إند Python أثناء بناء الواجهة)*
   - `BACKEND_URL` = `http://135-126-199-130.sslip.io`
5. اضغط **Save and Deploy**.
6. بعد انتهاء الرفع:
   - افتح `https://<اسم-مشروعك>.pages.dev/health` — يجب أن يرجع:
     ```json
     {"pages":"ok","backend_configured":true,"backend_status":200,"backend_ok":true}
     ```
   - افتح `https://<اسم-مشروعك>.pages.dev` وجرّب تسجيل الدخول والألعاب ولوحة `/admin`.

*(ملاحظة: لو أضفت `BACKEND_URL` بعد أول deploy، اعمل **Retry deployment** من لوحة Deployments لتفعيله.)*

---

## الخطوة 3 (اختيارية ومُوصى بها): تفعيل HTTPS كامل للـ VPS مجاناً بـ DuckDNS

الزائر يتصل بـ Cloudflare Pages عبر HTTPS بالفعل، لكن الاتصال بين Cloudflare Pages والـ VPS في الخطوة 1 يكون HTTP على بورت 80. لتشفير الاتصال بالكامل بينهما مجاناً:

1. سجّل في [DuckDNS](https://www.duckdns.org/) وأنشئ دومين فرعي مجاني (مثلاً `abdoquiz.duckdns.org`) موجّه إلى IP السيرفر `135.126.199.130`.
2. على الـ VPS عدّل `server_name` داخل `/etc/nginx/sites-available/abdoquiz`:
   ```nginx
   server_name abdoquiz.duckdns.org;
   ```
   ثم شغّل:
   ```bash
   sudo apt-get install -y certbot python3-certbot-nginx
   sudo nginx -t && sudo systemctl reload nginx
   sudo certbot --nginx -d abdoquiz.duckdns.org
   ```
3. في لوحة **Cloudflare Pages → Settings → Environment variables** غيّر:
   ```text
   BACKEND_URL = https://abdoquiz.duckdns.org
   ```
   ثم أعد نشر المشروع (**Retry deployment**).

---

## الخطوة 4: تحديث الموقع مستقبلاً

- **الواجهة (`/templates`, `/static`, `/functions`):** بمجرد ما ترفع `git push` على `main` في GitHub، **Cloudflare Pages** يعيد البناء والنشر تلقائياً.
- **الباك-إند (`app.py`, `requirements.txt`, `questions/`):** على الـ VPS شغّل:
  ```bash
  cd /opt/abdoquiz
  git pull origin main
  docker compose up -d --build
  ```

---

## بديل بدون Nginx (لو مش حابب تثبّت Nginx)
في `.env` على الـ VPS اجعل:
```env
BIND_HOST=0.0.0.0
HOST_PORT=80
```
ثم شغّل `docker compose up -d --build`. (لكن Nginx أفضل وأكثر استقراراً ويدعم Certbot HTTPS بسهولة.)

## بديل بدون Docker (`systemd`)
يمكنك استخدام ملف `deploy/abdoquiz.service` مع Python venv وتغيير `ExecStart` حسب مسارك كما هو معتاد، ثم `sudo systemctl enable --now abdoquiz`.
