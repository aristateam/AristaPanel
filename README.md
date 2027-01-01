<div align="center">

<img src="https://github.com/aristateam/AristaPanel/blob/main/Arista/assets/images/logo.png" alt="AriataPanel Logo" width="260"/>

<h1>AriataPanel</h1>

<p>
سیستم متن‌باز استخراج، اعتبارسنجی، دسته‌بندی و انتشار خودکار کانفیگ‌های پروکسی از منابع عمومی
<b>Telegram</b> و <b>GitHub</b>
</p>

<p>
به‌روزرسانی خودکار، حذف کانفیگ‌های مرده، خروجی در فرمت‌های مختلف و انتشار آماده برای استفاده.
</p>

<p>
<a href="https://t.me/aristapanel">
<img src="https://img.shields.io/badge/Telegram-229ED9?style=for-the-badge&logo=telegram&logoColor=white">
</a>
<a href="https://arista-panel.arista-panel.workers.dev/">
<img src="https://img.shields.io/badge/Web%20Panel-F38020?style=for-the-badge&logo=cloudflare&logoColor=white">
</a>
<a href="https://youtube.com/@aristaproject-m3o?si">
<img src="https://img.shields.io/badge/YouTube-FF0000?style=for-the-badge&logo=youtube&logoColor=white">
</a>
<a href="https://matrix.to/#/%23aristaproject:matrix.org">
<img src="https://img.shields.io/badge/Element-0DBD8B?style=for-the-badge&logo=element&logoColor=white">
</a>
<p align="center">
  <a href="https://t.me/AriataSub_Bot">
 <img src="https://img.shields.io/badge/Telegram_Bot-AriataSub-229ED9?style=for-the-badge&logo=telegram&logoColor=white">
  </a>
</p>
</p>

<p>

⚡ <b>به‌روزرسانی خودکار هر ۳۰ دقیقه</b> •
🚀 <b>متن‌باز</b> •
💙 <b>رایگان</b>

</p>

</div>

---

## ✨ قابلیت‌های اصلی

- 📡 استخراج خودکار کانفیگ از **Telegram** و **GitHub**
- ✅ اعتبارسنجی ساختار کانفیگ‌ها قبل از انتشار
- 🩺 **TCP Health Check** برای حذف کانفیگ‌های مرده
- ⚡ پردازش همزمان با **AsyncIO** و سیستم کش هوشمند
- 🔄 حذف کانفیگ‌های تکراری و ترکیب خروجی منابع
- 📦 خروجی در فرمت‌های **TXT، JSON (Sing-box) و YAML (Clash Meta)**
- 🔢 تفکیک خودکار کانفیگ‌ها بر اساس پورت
- 🤖 به‌روزرسانی خودکار با **GitHub Actions**

---

## 🧩 معماری

| مؤلفه | وظیفه |
|-------|-------|
| 📡 **telegram_extractor.py** | استخراج کانفیگ از کانال‌های عمومی تلگرام |
| 🐙 **github_extractor.py** | استخراج کانفیگ از مخازن GitHub |
| 🔗 **combine_configs.py** | ادغام خروجی‌ها و حذف کانفیگ‌های تکراری |
| ⚙️ **GitHub Actions** | اجرای خودکار، Commit و انتشار خروجی |

---

## 🩺 TCP Health Check

کانفیگ‌ها پیش از انتشار، به‌صورت خودکار از نظر دسترسی شبکه بررسی می‌شوند.

**ویژگی‌ها:**

- 🔍 استخراج Host و Port از کانفیگ‌های قابل بررسی
- 📡 تست مستقیم اتصال TCP با IPv4
- ⚡ حداکثر ۲۰۰ اتصال همزمان
- 🔄 تشخیص وضعیت با ۳ شکست متوالی
- 💾 ذخیره و تداوم وضعیت سلامت بین اجراها
- 🛡️ حذف خودکار کانفیگ‌های Dead پس از تأیید خرابی
- ⚪ پروتکل‌های غیرقابل‌بررسی TCP به‌صورت Unchecked حفظ می‌شوند

**نتیجه:** کانفیگ‌های در دسترس و کانفیگ‌های Unchecked در چرخه انتشار باقی می‌مانند و کانفیگ‌های Dead حذف می‌شوند.

### پروتکل‌های پشتیبانی‌شده

- VMess
- VLESS
- Trojan
- Shadowsocks
- Hysteria
- Hysteria2
- TUIC
- WireGuard

---

## 📌 ویژگی‌های تکمیلی

- 🚦 مدیریت خودکار کانال‌های غیرفعال
- 🔍 اعتبارسنجی اختصاصی برای هر پروتکل
- 🧹 حذف خودکار کانفیگ‌های تکراری
- 📊 دسته‌بندی بر اساس منبع، پروتکل و پورت
- 🌐 پشتیبانی از IPv4 و IPv6
- ⚡ بهینه‌سازی شده برای سرعت و مصرف منابع

## 🔢 تفکیک کانفیگ‌ها بر اساس پورت

سیستم **تفکیک خودکار** کانفیگ‌ها بر اساس پورت‌های معروف و متداول.

### 🎯 پورت‌های پشتیبانی‌شده

| پورت | کاربرد |
|:---:|:---|
| **80** | HTTP |
| **443** | HTTPS / TLS |
| **8080** | HTTP Proxy |
| **8443** | HTTPS Proxy |
| **2096** | Cloudflare CDN |
| **2087** | Cloudflare CDN |
| **2053** | Cloudflare CDN |
| **8880** | HTTP Proxy |
| **2083** | Cloudflare CDN |
| **2086** | Cloudflare CDN |
| **2095** | Cloudflare CDN |
| **2052** | Cloudflare CDN |
| **9443** | HTTPS Proxy |

---

<div align="center">

# 🤖 AriataSub Bot

### دستیار هوشمند دریافت سابسکریپشن‌های AriataPanel

برای دسترسی سریع‌تر و حرفه‌ای‌تر به سرویس‌های **AriataPanel** از ربات تلگرام استفاده کنید.

🚀 دریافت سابسکریپشن اختصاصی  
📦 انتخاب فرمت‌های TXT • Sing-box • Clash Meta  
🔍 فیلتر بر اساس پروتکل، منبع و پورت  
⚙️ ساخت لینک‌های سفارشی  
🔄 دریافت آخرین خروجی‌های به‌روزرسانی‌شده

<br>

<a href="https://t.me/AriataSub_Bot">
    <img src="https://img.shields.io/badge/Open_AriataSub_Bot-229ED9?style=for-the-badge&logo=telegram&logoColor=white">
</a>

</div>

---

## 📥 لینک‌های دسترسی به کانفیگ‌ها

در این بخش، خروجی‌ها بر اساس **نوع پردازش، فرمت فایل، منبع و پروتکل** به‌صورت مستقل تفکیک شده‌اند. ستون **ALL** شامل تمام پروتکل‌های همان منبع است.

### 📦 **خروجی‌های اصلی (نرمال)**

خروجی‌های استاندارد پروژه بدون حذف یا جایگزینی، مستقل از خروجی‌های SmartConfigMixer و optimizeConfigs در دسترس هستند.

<details>
<summary>📱 <b>کانفیگ‌های TXT</b></summary>

<br/>

| منبع | VLESS | VMess | Trojan | Shadowsocks | Hysteria | Hysteria2 | TUIC | WireGuard | سایر | ALL |
|:-----|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **تلگرام** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/telegram/vless.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/telegram/vmess.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/telegram/trojan.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/telegram/ss.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/telegram/hysteria.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/telegram/hysteria2.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/telegram/tuic.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/telegram/wireguard.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/telegram/other.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/telegram/ALL) |
| **گیت‌هاب** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/github/vless.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/github/vmess.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/github/trojan.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/github/ss.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/github/hysteria.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/github/hysteria2.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/github/tuic.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/github/wireguard.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/github/other.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/github/ALL) |
| **ترکیبی** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/combined/vless.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/combined/vmess.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/combined/trojan.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/combined/ss.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/combined/hysteria.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/combined/hysteria2.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/combined/tuic.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/combined/wireguard.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/combined/other.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/configs.txt/combined/ALL) |

</details>

<details>
<summary>🔷 <b>کانفیگ‌های JSON (Sing-box)</b></summary>

<br/>

| منبع | VLESS | VMess | Trojan | Shadowsocks | Hysteria | Hysteria2 | TUIC | WireGuard | سایر | ALL |
|:-----|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **تلگرام** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/telegram/vless.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/telegram/vmess.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/telegram/trojan.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/telegram/ss.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/telegram/hysteria.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/telegram/hysteria2.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/telegram/tuic.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/telegram/wireguard.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/telegram/other.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/telegram/ALL) |
| **گیت‌هاب** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/github/vless.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/github/vmess.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/github/trojan.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/github/ss.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/github/hysteria.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/github/hysteria2.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/github/tuic.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/github/wireguard.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/github/other.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/github/ALL) |
| **ترکیبی** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/combined/vless.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/combined/vmess.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/combined/trojan.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/combined/ss.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/combined/hysteria.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/combined/hysteria2.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/combined/tuic.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/combined/wireguard.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/combined/other.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.json/combined/ALL) |

</details>

<details>
<summary>🔶 <b>کانفیگ‌های YAML (Clash Meta)</b></summary>

<br/>

| منبع | VLESS | VMess | Trojan | Shadowsocks | Hysteria | Hysteria2 | TUIC | WireGuard | سایر | ALL |
|:-----|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **تلگرام** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/telegram/vless.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/telegram/vmess.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/telegram/trojan.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/telegram/ss.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/telegram/hysteria.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/telegram/hysteria2.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/telegram/tuic.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/telegram/wireguard.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/telegram/other.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/telegram/ALL) |
| **گیت‌هاب** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/github/vless.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/github/vmess.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/github/trojan.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/github/ss.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/github/hysteria.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/github/hysteria2.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/github/tuic.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/github/wireguard.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/github/other.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/github/ALL) |
| **ترکیبی** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/combined/vless.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/combined/vmess.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/combined/trojan.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/combined/ss.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/combined/hysteria.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/combined/hysteria2.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/combined/tuic.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/combined/wireguard.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/combined/other.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/config.yaml/combined/ALL) |

</details>

---

### 🛡️ **خروجی‌های Security**

خروجی‌های Security پس از اعمال فیلترهای امنیتی اختصاصی تولید می‌شوند و از خروجی‌های نرمال مستقل هستند. این بخش فقط شامل کانفیگ‌های معتبر با تنظیمات امنیتی مورد تأیید پروژه است.

**پروتکل‌های موجود در خروجی‌های Security:** VLESS، VMess، Trojan، Shadowsocks و Hysteria2. پروتکل‌های دیگر در این بخش منتشر نمی‌شوند؛ پشتیبانی آن‌ها در خروجی‌های نرمال و سایر بخش‌های پروژه بدون تغییر باقی می‌ماند.

<details>
<summary>🛡️ <b>Security TXT</b></summary>

| منبع | VLESS | VMess | Trojan | Shadowsocks | Hysteria2 | ALL |
|:-----|:---:|:---:|:---:|:---:|:---:|:---:|
| **تلگرام** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.txt/telegram/vless.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.txt/telegram/vmess.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.txt/telegram/trojan.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.txt/telegram/ss.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.txt/telegram/hysteria2.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.txt/telegram/ALL) |
| **گیت‌هاب** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.txt/github/vless.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.txt/github/vmess.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.txt/github/trojan.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.txt/github/ss.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.txt/github/hysteria2.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.txt/github/ALL) |
| **ترکیبی** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.txt/combined/vless.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.txt/combined/vmess.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.txt/combined/trojan.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.txt/combined/ss.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.txt/combined/hysteria2.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.txt/combined/ALL) |

</details>

<details>
<summary>🔷 <b>Security JSON (Sing-box)</b></summary>

| منبع | VLESS | VMess | Trojan | Shadowsocks | Hysteria2 | ALL |
|:-----|:---:|:---:|:---:|:---:|:---:|:---:|
| **تلگرام** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.json/telegram/vless.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.json/telegram/vmess.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.json/telegram/trojan.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.json/telegram/ss.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.json/telegram/hysteria2.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.json/telegram/ALL) |
| **گیت‌هاب** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.json/github/vless.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.json/github/vmess.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.json/github/trojan.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.json/github/ss.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.json/github/hysteria2.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.json/github/ALL) |
| **ترکیبی** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.json/combined/vless.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.json/combined/vmess.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.json/combined/trojan.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.json/combined/ss.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.json/combined/hysteria2.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.json/combined/ALL) |

</details>

<details>
<summary>🔶 <b>Security YAML (Clash Meta)</b></summary>

| منبع | VLESS | VMess | Trojan | Shadowsocks | Hysteria2 | ALL |
|:-----|:---:|:---:|:---:|:---:|:---:|:---:|
| **تلگرام** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.yaml/telegram/vless.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.yaml/telegram/vmess.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.yaml/telegram/trojan.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.yaml/telegram/ss.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.yaml/telegram/hysteria2.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.yaml/telegram/ALL) |
| **گیت‌هاب** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.yaml/github/vless.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.yaml/github/vmess.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.yaml/github/trojan.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.yaml/github/ss.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.yaml/github/hysteria2.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.yaml/github/ALL) |
| **ترکیبی** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.yaml/combined/vless.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.yaml/combined/vmess.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.yaml/combined/trojan.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.yaml/combined/ss.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.yaml/combined/hysteria2.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/Security.yaml/combined/ALL) |

</details>

---

### ⚙️ **خروجی‌های V2Ray Custom (JSON)**

خروجی‌های اختصاصی **V2Ray Custom** برای استفاده در کلاینت‌های سازگار با فرمت Xray ارائه می‌شوند. لینک‌ها بر اساس منبع و پروتکل تفکیک شده‌اند؛ گزینه **ALL** شامل تمام پروتکل‌های پشتیبانی‌شده در این خروجی است.

<details>
<summary>📡 <b>Telegram</b></summary>

| پروتکل | لینک اشتراک |
|:---|:---:|
| **ALL** | [📥 دریافت](https://raw.githubusercontent.com/aristateam/AristaPanel/main/Custom.json/telegram/All.json) |
| **VLESS** | [📥 دریافت](https://raw.githubusercontent.com/aristateam/AristaPanel/main/Custom.json/telegram/vless.json) |
| **VMess** | [📥 دریافت](https://raw.githubusercontent.com/aristateam/AristaPanel/main/Custom.json/telegram/vmess.json) |
| **Trojan** | [📥 دریافت](https://raw.githubusercontent.com/aristateam/AristaPanel/main/Custom.json/telegram/trojan.json) |
| **Shadowsocks** | [📥 دریافت](https://raw.githubusercontent.com/aristateam/AristaPanel/main/Custom.json/telegram/ss.json) |
| **Hysteria2** | [📥 دریافت](https://raw.githubusercontent.com/aristateam/AristaPanel/main/Custom.json/telegram/hysteria2.json) |

</details>

<details>
<summary>🐙 <b>GitHub</b></summary>

| پروتکل | لینک اشتراک |
|:---|:---:|
| **ALL** | [📥 دریافت](https://raw.githubusercontent.com/aristateam/AristaPanel/main/Custom.json/github/All.json) |
| **VLESS** | [📥 دریافت](https://raw.githubusercontent.com/aristateam/AristaPanel/main/Custom.json/github/vless.json) |
| **VMess** | [📥 دریافت](https://raw.githubusercontent.com/aristateam/AristaPanel/main/Custom.json/github/vmess.json) |
| **Trojan** | [📥 دریافت](https://raw.githubusercontent.com/aristateam/AristaPanel/main/Custom.json/github/trojan.json) |
| **Shadowsocks** | [📥 دریافت](https://raw.githubusercontent.com/aristateam/AristaPanel/main/Custom.json/github/ss.json) |
| **Hysteria2** | [📥 دریافت](https://raw.githubusercontent.com/aristateam/AristaPanel/main/Custom.json/github/hysteria2.json) |

</details>

---

### 🧩 **SmartConfigMixer**

<details>
<summary>📱 <b>کانفیگ‌های TXT</b></summary>

<br/>

| منبع | VLESS | VMess | Trojan | Shadowsocks | Hysteria2 | ALL |
|:-----|:---:|:---:|:---:|:---:|:---:|:---:|
| **تلگرام** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.txt/telegram/vless.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.txt/telegram/vmess.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.txt/telegram/trojan.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.txt/telegram/ss.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.txt/telegram/hysteria2.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.txt/telegram/ALL) |
| **گیت‌هاب** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.txt/github/vless.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.txt/github/vmess.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.txt/github/trojan.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.txt/github/ss.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.txt/github/hysteria2.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.txt/github/ALL) |
| **ترکیبی** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.txt/combined/vless.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.txt/combined/vmess.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.txt/combined/trojan.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.txt/combined/ss.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.txt/combined/hysteria2.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.txt/combined/ALL) |

</details>

<details>
<summary>🔷 <b>کانفیگ‌های JSON (Sing-box)</b></summary>

<br/>

| منبع | VLESS | VMess | Trojan | Shadowsocks | Hysteria2 | ALL |
|:-----|:---:|:---:|:---:|:---:|:---:|:---:|
| **تلگرام** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.json/telegram/vless.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.json/telegram/vmess.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.json/telegram/trojan.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.json/telegram/ss.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.json/telegram/hysteria2.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.json/telegram/ALL) |
| **گیت‌هاب** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.json/github/vless.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.json/github/vmess.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.json/github/trojan.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.json/github/ss.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.json/github/hysteria2.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.json/github/ALL) |
| **ترکیبی** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.json/combined/vless.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.json/combined/vmess.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.json/combined/trojan.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.json/combined/ss.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.json/combined/hysteria2.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.json/combined/ALL) |

</details>

<details>
<summary>🔶 <b>کانفیگ‌های YAML (Clash Meta)</b></summary>

<br/>

| منبع | VLESS | VMess | Trojan | Shadowsocks | Hysteria2 | ALL |
|:-----|:---:|:---:|:---:|:---:|:---:|:---:|
| **تلگرام** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.yaml/telegram/vless.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.yaml/telegram/vmess.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.yaml/telegram/trojan.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.yaml/telegram/ss.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.yaml/telegram/hysteria2.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.yaml/telegram/ALL) |
| **گیت‌هاب** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.yaml/github/vless.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.yaml/github/vmess.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.yaml/github/trojan.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.yaml/github/ss.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.yaml/github/hysteria2.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.yaml/github/ALL) |
| **ترکیبی** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.yaml/combined/vless.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.yaml/combined/vmess.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.yaml/combined/trojan.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.yaml/combined/ss.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.yaml/combined/hysteria2.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/SmartConfigMixer.yaml/combined/ALL) |

</details>

---

### ⚙️ **optimizeConfigs**

<details>
<summary>📱 <b>کانفیگ‌های TXT</b></summary>

<br/>

| منبع | VLESS | VMess | Trojan | Shadowsocks | Hysteria2 | ALL |
|:-----|:---:|:---:|:---:|:---:|:---:|:---:|
| **تلگرام** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.txt/telegram/vless.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.txt/telegram/vmess.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.txt/telegram/trojan.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.txt/telegram/ss.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.txt/telegram/hysteria2.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.txt/telegram/ALL) |
| **گیت‌هاب** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.txt/github/vless.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.txt/github/vmess.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.txt/github/trojan.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.txt/github/ss.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.txt/github/hysteria2.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.txt/github/ALL) |
| **ترکیبی** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.txt/combined/vless.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.txt/combined/vmess.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.txt/combined/trojan.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.txt/combined/ss.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.txt/combined/hysteria2.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.txt/combined/ALL) |

</details>

<details>
<summary>🔷 <b>کانفیگ‌های JSON (Sing-box)</b></summary>

<br/>

| منبع | VLESS | VMess | Trojan | Shadowsocks | Hysteria2 | ALL |
|:-----|:---:|:---:|:---:|:---:|:---:|:---:|
| **تلگرام** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.json/telegram/vless.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.json/telegram/vmess.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.json/telegram/trojan.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.json/telegram/ss.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.json/telegram/hysteria2.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.json/telegram/ALL) |
| **گیت‌هاب** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.json/github/vless.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.json/github/vmess.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.json/github/trojan.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.json/github/ss.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.json/github/hysteria2.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.json/github/ALL) |
| **ترکیبی** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.json/combined/vless.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.json/combined/vmess.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.json/combined/trojan.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.json/combined/ss.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.json/combined/hysteria2.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.json/combined/ALL) |

</details>

<details>
<summary>🔶 <b>کانفیگ‌های YAML (Clash Meta)</b></summary>

<br/>

| منبع | VLESS | VMess | Trojan | Shadowsocks | Hysteria2 | ALL |
|:-----|:---:|:---:|:---:|:---:|:---:|:---:|
| **تلگرام** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.yaml/telegram/vless.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.yaml/telegram/vmess.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.yaml/telegram/trojan.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.yaml/telegram/ss.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.yaml/telegram/hysteria2.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.yaml/telegram/ALL) |
| **گیت‌هاب** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.yaml/github/vless.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.yaml/github/vmess.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.yaml/github/trojan.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.yaml/github/ss.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.yaml/github/hysteria2.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.yaml/github/ALL) |
| **ترکیبی** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.yaml/combined/vless.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.yaml/combined/vmess.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.yaml/combined/trojan.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.yaml/combined/ss.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.yaml/combined/hysteria2.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/optimizeConfigs.yaml/combined/ALL) |

</details>

---

## 🔢 لینک‌های دسترسی به کانفیگ‌های تفکیک‌شده بر اساس پورت

<details>
<summary>📱 <b>کانفیگ‌های TXT</b></summary>

<br/>

| منبع | ۸۰ | ۴۴۳ | ۸۰۸۰ | ۸۴۴۳ | ۲۰۹۶ | ۲۰۸۷ | ۲۰۵۳ | ۸۸۸۰ | ۲۰۸۳ | ۲۰۸۶ | ۲۰۹۵ | ۲۰۵۲ | ۹۴۴۳ | سایر | ALL |
|:-----|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **تلگرام** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/telegram/port_80.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/telegram/port_443.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/telegram/port_8080.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/telegram/port_8443.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/telegram/port_2096.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/telegram/port_2087.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/telegram/port_2053.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/telegram/port_8880.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/telegram/port_2083.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/telegram/port_2086.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/telegram/port_2095.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/telegram/port_2052.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/telegram/port_9443.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/telegram/other_ports.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/telegram/all_ports.txt) |
| **گیت‌هاب** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/github/port_80.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/github/port_443.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/github/port_8080.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/github/port_8443.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/github/port_2096.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/github/port_2087.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/github/port_2053.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/github/port_8880.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/github/port_2083.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/github/port_2086.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/github/port_2095.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/github/port_2052.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/github/port_9443.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/github/other_ports.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/github/all_ports.txt) |
| **ترکیبی** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/combined/port_80.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/combined/port_443.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/combined/port_8080.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/combined/port_8443.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/combined/port_2096.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/combined/port_2087.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/combined/port_2053.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/combined/port_8880.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/combined/port_2083.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/combined/port_2086.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/combined/port_2095.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/combined/port_2052.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/combined/port_9443.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/combined/other_ports.txt) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.txt/combined/all_ports.txt) |

</details>

<details>
<summary>🔷 <b>کانفیگ‌های JSON (SingBox)</b></summary>

<br/>

| منبع | ۸۰ | ۴۴۳ | ۸۰۸۰ | ۸۴۴۳ | ۲۰۹۶ | ۲۰۸۷ | ۲۰۵۳ | ۸۸۸۰ | ۲۰۸۳ | ۲۰۸۶ | ۲۰۹۵ | ۲۰۵۲ | ۹۴۴۳ | سایر | ALL |
|:-----|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **تلگرام** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/telegram/port_80.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/telegram/port_443.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/telegram/port_8080.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/telegram/port_8443.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/telegram/port_2096.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/telegram/port_2087.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/telegram/port_2053.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/telegram/port_8880.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/telegram/port_2083.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/telegram/port_2086.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/telegram/port_2095.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/telegram/port_2052.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/telegram/port_9443.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/telegram/other_ports.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/telegram/all_ports.json) |
| **گیت‌هاب** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/github/port_80.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/github/port_443.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/github/port_8080.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/github/port_8443.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/github/port_2096.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/github/port_2087.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/github/port_2053.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/github/port_8880.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/github/port_2083.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/github/port_2086.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/github/port_2095.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/github/port_2052.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/github/port_9443.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/github/other_ports.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/github/all_ports.json) |
| **ترکیبی** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/combined/port_80.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/combined/port_443.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/combined/port_8080.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/combined/port_8443.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/combined/port_2096.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/combined/port_2087.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/combined/port_2053.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/combined/port_8880.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/combined/port_2083.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/combined/port_2086.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/combined/port_2095.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/combined/port_2052.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/combined/port_9443.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/combined/other_ports.json) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.json/combined/all_ports.json) |

</details>

<details>
<summary>🔶 <b>کانفیگ‌های YAML (ClashMeta)</b></summary>

<br/>

| منبع | ۸۰ | ۴۴۳ | ۸۰۸۰ | ۸۴۴۳ | ۲۰۹۶ | ۲۰۸۷ | ۲۰۵۳ | ۸۸۸۰ | ۲۰۸۳ | ۲۰۸۶ | ۲۰۹۵ | ۲۰۵۲ | ۹۴۴۳ | سایر | ALL |
|:-----|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **تلگرام** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/telegram/port_80.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/telegram/port_443.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/telegram/port_8080.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/telegram/port_8443.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/telegram/port_2096.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/telegram/port_2087.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/telegram/port_2053.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/telegram/port_8880.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/telegram/port_2083.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/telegram/port_2086.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/telegram/port_2095.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/telegram/port_2052.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/telegram/port_9443.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/telegram/other_ports.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/telegram/all_ports.yaml) |
| **گیت‌هاب** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/github/port_80.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/github/port_443.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/github/port_8080.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/github/port_8443.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/github/port_2096.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/github/port_2087.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/github/port_2053.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/github/port_8880.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/github/port_2083.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/github/port_2086.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/github/port_2095.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/github/port_2052.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/github/port_9443.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/github/other_ports.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/github/all_ports.yaml) |
| **ترکیبی** | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/combined/port_80.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/combined/port_443.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/combined/port_8080.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/combined/port_8443.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/combined/port_2096.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/combined/port_2087.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/combined/port_2053.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/combined/port_8880.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/combined/port_2083.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/combined/port_2086.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/combined/port_2095.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/combined/port_2052.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/combined/port_9443.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/combined/other_ports.yaml) | [📥](https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/port.yaml/combined/all_ports.yaml) |

</details>

---

## 🌐 پنل‌ها

### 🔐 پنل اختصاصی

برای ساخت **پنل اختصاصی شخصی بر بستر Cloudflare**، ابتدا فایل **`worker.js`** را از مخزن دریافت کنید. 
راهنمای کامل نصب، پیکربندی و استقرار پنل در آموزش‌های رسمی آریستا در کانال تلگرام و یوتیوب ارائه شده است.

<p align="center">
  <a href="https://t.me/aristapanel/1255">
    <img src="https://img.shields.io/badge/📖_Private_Panel_Setup_Guide-229ED9?style=for-the-badge&logo=telegram&logoColor=white" alt="Private Panel Setup Guide">
  </a>
</p>

---

## 📱 AristaVpn | کلاینت رسمی اندروید آریستا

**AristaVpn** کلاینت اختصاصی اندروید برای استفاده از سابسکریپشن‌های **AristaPanel** است. این برنامه با موتور **Xray**، امکان وارد کردن و اجرای اشتراک‌های AristaPanel را در محیط اندروید فراهم می‌کند.

- 📥 دریافت و به‌روزرسانی سابسکریپشن‌های AristaPanel
- 🔐 اتصال به سرورها با موتور Xray
- 📱 نسخه اندروید با شناسه برنامه اختصاصی AristaVpn

<p align="center">
  <a href="https://github.com/aristateam/AristaVpn_Android">
    <img src="https://img.shields.io/badge/Source_Code-AristaVpn-181717?style=for-the-badge&logo=github&logoColor=white" alt="AristaVpn Source Code">
  </a>
  <a href="https://github.com/aristateam/AristaVpn_Android/releases">
    <img src="https://img.shields.io/badge/Download-Latest_Release-2ea44f?style=for-the-badge&logo=android&logoColor=white" alt="Download AristaVpn">
  </a>
</p>

---

## 📱 کلاینت‌های پشتیبانی‌شده

برای استفاده از خروجی‌های AriataPanel می‌توانید از کلاینت‌های زیر استفاده کنید:

| نام کلاینت | سیستم‌عامل | لینک دانلود |
|:-----------|:-----------|:-----------:|
| **V2rayNG** | Android | [📥](https://github.com/2dust/v2rayNG/releases) |
| **Hiddify** | Android • iOS • Windows • macOS • Linux | [📥](https://github.com/hiddify/hiddify-app/releases) |
| **NekoBox** | Android | [📥](https://github.com/MatsuriDayo/NekoBoxForAndroid/releases) |
| **SingBox** | Android • iOS • Windows • macOS • Linux | [📥](https://github.com/SagerNet/sing-box/releases) |
| **ClashMeta** | Android • iOS • Windows • macOS • Linux | [📥](https://github.com/MetaCubeX/Clash.Meta/releases) |
| **v2rayN** | Windows | [📥](https://github.com/2dust/v2rayN/releases) |
| **Nekoray** | Windows • macOS • Linux | [📥](https://github.com/MatsuriDayo/nekoray/releases) |
| **Streisand** | Windows • macOS • Linux | [📥](https://github.com/SagerNet/Streisand/releases) |
| **Shadowrocket** | iOS | [📥](https://apps.apple.com/app/shadowrocket/id932747118) |
| **FairVPN** | iOS • macOS | [📥](https://apps.apple.com/app/fairvpn/id1533888676) |
| **V2Box** | iOS | [📥](https://apps.apple.com/app/v2box-v2ray-client/id6446814690) |
| **FoXray** | iOS | [📥](https://apps.apple.com/app/foxray/id6448898396) |

---

<div align="center">

# 📡 بانک اطلاعات IPهای برتر

### ⚡ آخرین نتایج اسکن به‌صورت زنده در دسترس است

<br>

<a href="https://github.com/aristateam/AristaPanel/tree/main/best_ip">
    <img src="https://img.shields.io/badge/⚡_BEST_IPS-LIVE-00C853?style=for-the-badge&logo=github&logoColor=white&labelColor=111827" alt="BEST IPS">
</a>

<br><br>

⭐ **مشاهده لیست کامل IPهای رتبه‌بندی‌شده**  
🚀 **Score • TTFB • Protocol • CDN • Domain • Country • City • Provider**

</div>

---

<div align="center">

<table border="0" cellpadding="20" style="background: linear-gradient(135deg, #1a1a2e, #16213e); border-radius: 20px; border: 2px solid #e94560; margin: 0 auto;">
  <tr>
    <td align="center" style="padding: 25px 40px;">
      <span style="font-size: 1.8em; color: #e94560;">❤️</span>
      <span style="font-size: 1.5em; color: #ffffff; font-weight: bold;"> ساخته شده توسط تیم آریستا </span>
      <span style="font-size: 1.8em; color: #e94560;">❤️</span>
      <br>
      <span style="font-size: 1.2em; color: #ffd700;">🇲‌🇲‌🇩‌</span>
    </td>
  </tr>
</table>

<br>

## ⭐ حمایت

اگر این پروژه برای شما مفید بود، لطفاً با ⭐ در GitHub از ما حمایت کنید.

</div>
