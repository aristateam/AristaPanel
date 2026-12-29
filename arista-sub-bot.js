const CONFIG = {
  BOT_TOKEN: "8774477383:AAHtNa9rNXmm0E9BIiZuITtxtK1JnCcx-co",
  CHANNEL_USERNAME: "@aristapanel",
  CHANNEL_ID: "@aristapanel",
  GITHUB_RAW: "https://raw.githubusercontent.com/aristateam/AristaPanel/refs/heads/main/",
};

const COUNTS = ["50", "100", "150", "200", "250", "300", "400", "500", "ALL"];

const SOURCES = [
  { id: "telegram", label: "📡 Telegram" },
  { id: "github", label: "🐙 GitHub" },
  { id: "combined", label: "⚡ Combined" },
];

const PORTS = ["80", "443", "8080", "8443", "2096", "2087", "2053", "8880", "2083", "2086", "2095", "2052", "9443", "other", "ALL"];

const PROTOCOLS = ["ALL", "vless", "vmess", "trojan", "ss", "hysteria", "hysteria2", "tuic", "wireguard", "other"];
const FEATURE_PROTOCOLS = ["ALL", "vless", "vmess", "trojan", "ss", "hysteria2"];
const SECURITY_PROTOCOLS = ["ALL", "vless", "vmess", "trojan", "ss", "hysteria2"];

const CLIENT_CONFIG = {
  hiddify: { format: 'txt', displayName: 'Hiddify' },
  v2rayng: { format: 'txt', displayName: 'V2RayNG' },
  nekobox: { format: 'txt', displayName: 'NekoBox' },
  v2rayn: { format: 'txt', displayName: 'v2rayN' },
  nekoray: { format: 'txt', displayName: 'Nekoray' },
  singbox: { format: 'json', displayName: 'SingBox' },
  clashmeta: { format: 'yaml', displayName: 'Clash Meta' },
  clash: { format: 'yaml', displayName: 'Clash' },
  karing: { format: 'yaml', displayName: 'Karing' },
  foxray: { format: 'yaml', displayName: 'FoXray' },
  shadowrocket: { format: 'yaml', displayName: 'Shadowrocket' },
  fairvpn: { format: 'yaml', displayName: 'FairVPN' },
  v2box: { format: 'yaml', displayName: 'V2Box' },
  streisand: { format: 'json', displayName: 'Streisand' }
};

function isValidFormat(format) {
  return format === "txt" || format === "json" || format === "yaml";
}

function isValidSource(source) {
  return source === "telegram" || source === "github" || source === "combined";
}

function isValidCount(count) {
  return COUNTS.includes(count);
}

function isValidPort(port) {
  return PORTS.includes(port);
}

function isValidProtocol(protocol) {
  return PROTOCOLS.includes(protocol);
}

function isValidSecurityProtocol(protocol) {
  return SECURITY_PROTOCOLS.includes(protocol);
}

function buildSubscriptionUrl(format, source, protocol = "ALL") {
  if (!isValidFormat(format) || !isValidSource(source) || !isValidProtocol(protocol)) {
    return null;
  }
  const folder = format === "txt" ? "configs.txt" : `config.${format}`;
  if (protocol === "ALL") {
    return `${CONFIG.GITHUB_RAW}${folder}/${source}/ALL`;
  }
  return `${CONFIG.GITHUB_RAW}${folder}/${source}/${protocol}.${format}`;
}

function buildSecuritySubscriptionUrl(format, source, protocol = "ALL") {
  if (!isValidFormat(format) || !isValidSource(source) || !isValidSecurityProtocol(protocol)) {
    return null;
  }
  const folder = `Security.${format}`;
  if (protocol === "ALL") {
    return `${CONFIG.GITHUB_RAW}${folder}/${source}/ALL`;
  }
  return `${CONFIG.GITHUB_RAW}${folder}/${source}/${protocol}.${format}`;
}

function buildPortSubscriptionUrl(format, source, port) {
  if (!isValidFormat(format) || !isValidSource(source) || !isValidPort(port)) {
    return null;
  }
  const base = CONFIG.GITHUB_RAW;
  const extension = format === "txt" ? "txt" : format === "json" ? "json" : "yaml";
  const folder = format === "txt" ? "port.txt" : `port.${format}`;
  let filename;
  if (port === "ALL") {
    filename = `all_ports.${extension}`;
  } else if (port === "other") {
    filename = `other_ports.${extension}`;
  } else {
    filename = `port_${port}.${extension}`;
  }
  return `${base}${folder}/${source}/${filename}`;
}

async function buildProtocolSubscriptionUrl(format, source, protocol) {
  return buildSubscriptionUrl(format, source, protocol);
}

function getLink(format, source, protocol = "ALL") {
  return buildSubscriptionUrl(format, source, protocol);
}

function getPortLink(format, source, port) {
  return buildPortSubscriptionUrl(format, source, port);
}

function getProtocolLink(format, source, protocol) {
  return buildProtocolSubscriptionUrl(format, source, protocol);
}

function getQuickLink(client) {
  const config = CLIENT_CONFIG[client];
  if (!config) return null;
  return getLink(config.format, 'combined', 'ALL');
}

function getFeatureUrl(feature, format, source, protocol = "ALL") {
  if (!["smart", "optimize"].includes(feature) || !isValidFormat(format) || !isValidSource(source) || !FEATURE_PROTOCOLS.includes(protocol)) return null;
  const folder = feature === "smart" ? "SmartConfigMixer" : "optimizeConfigs";
  const path = protocol === "ALL" ? `${source}/ALL/ALL.${format}` : `${source}/${protocol}.${format}`;
  return `${CONFIG.GITHUB_RAW}${folder}.${format}/${path}`;
}

const CLIENTS = [
  { name: "V2rayNG", os: "Android", url: "https://github.com/2dust/v2rayNG/releases" },
  { name: "Hiddify", os: "Android • iOS • Windows • macOS • Linux", url: "https://github.com/hiddify/hiddify-app/releases" },
  { name: "NekoBox", os: "Android", url: "https://github.com/MatsuriDayo/NekoBoxForAndroid/releases" },
  { name: "SingBox", os: "Android • iOS • Windows • macOS • Linux", url: "https://github.com/SagerNet/sing-box/releases" },
  { name: "ClashMeta", os: "Android • iOS • Windows • macOS • Linux", url: "https://github.com/MetaCubeX/Clash.Meta/releases" },
  { name: "v2rayN", os: "Windows", url: "https://github.com/2dust/v2rayN/releases" },
  { name: "Nekoray", os: "Windows • macOS • Linux", url: "https://github.com/MatsuriDayo/nekoray/releases" },
  { name: "Streisand", os: "Windows • macOS • Linux", url: "https://github.com/SagerNet/Streisand/releases" },
  { name: "Shadowrocket", os: "iOS", url: "https://apps.apple.com/app/shadowrocket/id932747118" },
  { name: "FairVPN", os: "iOS • macOS", url: "https://apps.apple.com/app/fairvpn/id1533888676" },
  { name: "V2Box", os: "iOS", url: "https://apps.apple.com/app/v2box-v2ray-client/id6446814690" },
  { name: "FoXray", os: "iOS", url: "https://apps.apple.com/app/foxray/id6448898396" },
  { name: "Karing", os: "Android • iOS • Windows • macOS • Linux", url: "https://github.com/KaringX/karing/releases" },
];

const USER_STATE = new Map();

const FORMAT_MAP = new Map([
  ['txt', new Set([
    'txt', 'text', 'متنی', 'تکست',
    'v2rayng', 'v2ray ng', 'v2ray', 'v2ray-ng', 'v2rayn', 'v2ray n', 'v2ray-n',
    'ویتوری', 'وی تو ری', 'وی تو ری ان جی', 'وی‌تو‌ری', 'وی‌تو‌ری‌ان‌جی', 'وی توری', 'ویتورای', 'ویتورای ان جی',
    'hiddify', 'هیدیفای', 'هدیفای', 'هیدی فای', 'هدی فای', 'هیدیفای',
    'nekobox', 'nekobox', 'neko', 'نکوباکس', 'نکو باکس', 'نکو',
    'nekoray', 'نکورای', 'نکو ری'
  ])],
  ['json', new Set([
    'json', 'singbox', 'sing box', 'sing', 'sb',
    'سینگ', 'سینگ باکس', 'سینگ‌باکس', 'سینگباکس',
    'streisand', 'استریسند'
  ])],
  ['yaml', new Set([
    'yaml', 'clash', 'clashmeta', 'clash meta', 'meta',
    'کلش', 'کلش متا', 'کلش‌متا', 'متا',
    'karing', 'karing vpn', 'کارینگ', 'کارینگ وی پی ان',
    'foxray', 'فاکسری', 'فاکس ری', 'fox ray',
    'shadowrocket', 'شادوراکت', 'شادو راکت', 'shadow rocket',
    'fairvpn', 'فیروی‌پی‌ان', 'fair vpn', 'فیر وی پی ان',
    'v2box', 'وی تو باکس', 'v2 box', 'وی‌تو‌باکس'
  ])]
]);

const SOURCE_MAP = new Map([
  ['telegram', new Set(['telegram', 'تلگرام', 'تل', 'tg', 'تلگ', 'تلگر', 'تی جی'])],
  ['github', new Set(['github', 'گیت', 'گیتهاب', 'گیت هاب', 'gh', 'گیت‌هاب', 'گیتهاب', 'گیته'])],
  ['combined', new Set(['combined', 'ترکیبی', 'میکس', 'هردو', 'هر دو', 'کامباین', 'کامبایند', 'همه'])]
]);

const COUNT_MAP = new Map([
  ['50', new Set(['50', 'پنجاه', 'fifty', '۵۰'])],
  ['100', new Set(['100', 'صد', 'one hundred', '۱۰۰'])],
  ['150', new Set(['150', 'صد و پنجاه', 'one hundred fifty', '۱۵۰'])],
  ['200', new Set(['200', 'دویست', 'two hundred', '۲۰۰'])],
  ['250', new Set(['250', 'دویست و پنجاه', 'two hundred fifty', '۲۵۰'])],
  ['300', new Set(['300', 'سیصد', 'three hundred', '۳۰۰'])],
  ['400', new Set(['400', 'چهارصد', 'four hundred', '۴۰۰'])],
  ['500', new Set(['500', 'پانصد', 'five hundred', '۵۰۰'])],
  ['ALL', new Set(['all', 'همه', 'کامل', 'full', 'تمام', 'همه', 'ال'])]
]);

const PORT_MAP = new Map([
  ['80', new Set(['80', 'هشتاد', '۸۰'])],
  ['443', new Set(['443', 'چهارصد و چهل و سه', '۴۴۳'])],
  ['8080', new Set(['8080', 'هشت هزار و هشتاد', '۸۰۸۰'])],
  ['8443', new Set(['8443', 'هشت هزار و چهارصد و چهل و سه', '۸۴۴۳'])],
  ['2096', new Set(['2096', 'دو هزار و نود و شش', '۲۰۹۶'])],
  ['2087', new Set(['2087', 'دو هزار و هشتاد و هفت', '۲۰۸۷'])],
  ['2053', new Set(['2053', 'دو هزار و پنجاه و سه', '۲۰۵۳'])],
  ['8880', new Set(['8880', 'هشت هزار و هشتصد و هشتاد', '۸۸۸۰'])],
  ['2083', new Set(['2083', 'دو هزار و هشتاد و سه', '۲۰۸۳'])],
  ['2086', new Set(['2086', 'دو هزار و هشتاد و شش', '۲۰۸۶'])],
  ['2095', new Set(['2095', 'دو هزار و نود و پنج', '۲۰۹۵'])],
  ['2052', new Set(['2052', 'دو هزار و پنجاه و دو', '۲۰۵۲'])],
  ['9443', new Set(['9443', 'نه هزار و چهارصد و چهل و سه', '۹۴۴۳'])],
  ['other', new Set(['other', 'سایر', 'دیگر', 'بقیه', 'متفرقه'])],
  ['ALL', new Set(['all', 'همه پورت', 'تمام پورت‌ها', 'همه', 'ال'])]
]);

const PROTOCOL_MAP = new Map([
  ['ALL', new Set(['all', 'همه', 'کامل', 'full', 'همه پروتکل', 'تمامی پروتکل', 'ال'])],
  ['vless', new Set(['vless', 'وی لس', 'ویلس', 'vl', 'vls', 'وی‌لس', 'ولس'])],
  ['vmess', new Set(['vmess', 'وی مس', 'ویمس', 'vm', 'وی‌مس', 'ومس'])],
  ['trojan', new Set(['trojan', 'تروجان', 'تراجان', 'tr', 'تروژان', 'تروجن'])],
  ['ss', new Set(['ss', 'شادوساکس', 'شادو ساکس', 'shadowsocks', 'shadow socks', 'سایه سوکس', 'شادو', 'ساکس'])],
  ['hysteria2', new Set(['hysteria2', 'هیستریا۲', 'hy2', 'hy', 'هیستریا دو', 'هیستریا ۲'])],
  ['hysteria', new Set(['hysteria', 'هیستریا'])],
  ['tuic', new Set(['tuic', 'توییک'])],
  ['wireguard', new Set(['wireguard', 'wire guard', 'وایرگارد', 'وایر گارد'])],
  ['other', new Set(['other', 'سایر', 'متفرقه'])]
]);

const CLIENT_MAP = new Map([
  ['hiddify', new Set(['hiddify', 'هیدیفای', 'هدیفای', 'هیدی فای', 'هدی فای', 'هیدیفای'])],
  ['v2rayng', new Set(['v2rayng', 'v2ray ng', 'v2ray', 'v2ray-ng', 'v2ray n', 'v2ray-n', 'ویتوری', 'وی تو ری', 'وی تو ری ان جی', 'وی‌تو‌ری', 'وی‌تو‌ری‌ان‌جی', 'وی توری', 'ویتورای', 'ویتورای ان جی'])],
  ['nekobox', new Set(['nekobox', 'nekobox', 'neko', 'نکوباکس', 'نکو باکس', 'نکو'])],
  ['v2rayn', new Set(['v2rayn', 'v2ray n', 'v2ray-n', 'وی تو ری ان', 'وی‌تو‌آر ان'])],
  ['nekoray', new Set(['nekoray', 'نکورای', 'نکو ری'])],
  ['singbox', new Set(['singbox', 'sing box', 'sing', 'sb', 'سینگ', 'سینگ باکس', 'سینگ‌باکس', 'سینگباکس'])],
  ['clashmeta', new Set(['clashmeta', 'clash meta', 'clash', 'meta', 'کلش', 'کلش متا', 'کلش‌متا', 'متا'])],
  ['karing', new Set(['karing', 'karing vpn', 'کارینگ', 'کارینگ وی پی ان'])],
  ['foxray', new Set(['foxray', 'فاکسری', 'فاکس ری', 'fox ray'])],
  ['shadowrocket', new Set(['shadowrocket', 'شادوراکت', 'شادو راکت', 'shadow rocket'])],
  ['fairvpn', new Set(['fairvpn', 'فیروی‌پی‌ان', 'fair vpn', 'فیر وی پی ان'])],
  ['v2box', new Set(['v2box', 'وی تو باکس', 'v2 box', 'وی‌تو‌باکس'])],
  ['streisand', new Set(['streisand', 'استریسند'])]
]);

const OS_MAP = new Map([
  ['Android', new Set(['android', 'اندروید', 'اندروید'])],
  ['Windows', new Set(['windows', 'ویندوز', 'ویندوز'])],
  ['macOS', new Set(['macos', 'مک', 'mac', 'مک او اس', 'مک'])],
  ['iOS', new Set(['ios', 'آیفون', 'iphone', 'ای او اس', 'آی او اس'])],
  ['Linux', new Set(['linux', 'لینوکس', 'لینوکس'])]
]);

const INTENT_KEYWORDS = new Map([
  ['subscription', new Set(['ساب', 'اشتراک', 'کانفیگ', 'لینک', 'subscription', 'config', 'vpn', 'پروکسی', 'proxy', 'سابسکریپشن'])],
  ['port_subscription', new Set(['پورت', 'port', 'پورت تفکیک', 'port subscription', 'پورت', 'پورت ها'])],
  ['protocol_subscription', new Set(['پروتکل', 'protocol', 'وی لس', 'vless', 'وی مس', 'vmess', 'تروجان', 'trojan', 'شادوساکس', 'ss', 'هیستریا', 'hysteria', 'همه پروتکل'])],
  ['download_client', new Set(['دانلود', 'دریافت', 'نصب', 'کلاینت', 'اپلیکیشن', 'اپ', 'برنامه', 'install', 'download', 'client', 'application', 'app', 'گرفتن', 'بارگیری'])],
  ['help', new Set(['help', 'راهنما', 'کمک', '?', 'راهنمایی', 'راهنمای'])],
  ['channel', new Set(['channel', 'کانال', 'عضویت', 'join'])],
  ['start', new Set(['start', 'شروع', 'استارت', 'home', 'منو', 'menu', 'خانه', 'ابتدا'])],
  ['back', new Set(['back', 'بازگشت', 'برگشت', 'قبلی', 'عقب'])]
]);

function getWelcomeText(isStart = false) {
  if (isStart) {
    return "⚡ <b>AriataPanel</b>\n\n" +
      "✨ به ربات رسمی <b>آریستا</b> خوش آمدید.\n\n" +
      "🔄 <b>ساب‌ها هر ۳۰ دقیقه بصورت خودکار بروزرسانی میشوند</b>\n\n" +
      "📋 <b>راه‌های دریافت کانفیگ:</b>\n" +
      "1️⃣ استفاده از دکمه‌های زیر\n" +
      "2️⃣ تایپ دستی (مثال‌ها را در بخش راهنما ببینید)\n\n" +
      "💡 <b>توصیه می‌شود قبل از استفاده از خدمات ربات، حتماً بخش راهنما را مطالعه کنید تا با تمام قابلیت‌های ربات آشنا شوید.</b>\n\n" +
      "📋 لطفاً نوع خروجی مورد نظر خود را انتخاب کنید یا دستور خود را تایپ کنید:";
  }
  return "⚡ <b>AriataPanel</b>\n\n📋 لطفاً نوع خروجی مورد نظر خود را انتخاب کنید.";
}

function normalizeText(text) {
  if (!text) return '';
  let normalized = text;
  const persianNumbers = /[۰-۹]/g;
  const arabicNumbers = /[٠-٩]/g;
  normalized = normalized.replace(persianNumbers, (match) => {
    return String.fromCharCode(match.charCodeAt(0) - 1728);
  });
  normalized = normalized.replace(arabicNumbers, (match) => {
    return String.fromCharCode(match.charCodeAt(0) - 1584);
  });
  normalized = normalized.replace(/\u200C/g, ' ');
  normalized = normalized.replace(/\s+/g, ' ').trim();
  normalized = normalized.replace(/[،؛؟!@#$%^&*()_+={}\[\]\\|;:'",.<>\/?]/g, ' ');
  normalized = normalized.replace(/\s+/g, ' ').trim();
  normalized = normalized.toLowerCase();
  return normalized;
}

function detectIntent(text) {
  const normalized = normalizeText(text);
  for (const [protocol, keywords] of PROTOCOL_MAP) {
    for (const keyword of keywords) {
      if (normalized.includes(keyword)) {
        return 'protocol_subscription';
      }
    }
  }
  for (const [intent, keywords] of INTENT_KEYWORDS) {
    for (const keyword of keywords) {
      if (normalized.includes(keyword)) {
        return intent;
      }
    }
  }
  return 'subscription';
}

function detectFormat(text) {
  const normalized = normalizeText(text);
  for (const [format, keywords] of FORMAT_MAP) {
    for (const keyword of keywords) {
      if (normalized.includes(keyword)) {
        return format;
      }
    }
  }
  return null;
}

function detectSource(text) {
  const normalized = normalizeText(text);
  for (const [source, keywords] of SOURCE_MAP) {
    for (const keyword of keywords) {
      if (normalized.includes(keyword)) {
        return source;
      }
    }
  }
  return null;
}

function detectCount(text) {
  const normalized = normalizeText(text);
  const words = normalized.split(/\s+/);
  const numbers = normalized.match(/\d+/g);
  if (numbers) {
    const sortedNumbers = numbers.sort((a, b) => b.length - a.length || b - a);
    for (const num of sortedNumbers) {
      if (COUNTS.includes(num)) {
        return num;
      }
    }
  }
  for (const word of words) {
    for (const [count, keywords] of COUNT_MAP) {
      for (const keyword of keywords) {
        if (word === keyword) {
          return count;
        }
      }
    }
  }
  return null;
}

function detectPort(text) {
  const normalized = normalizeText(text);
  for (const [port, keywords] of PORT_MAP) {
    for (const keyword of keywords) {
      if (normalized.includes(keyword)) {
        return port;
      }
    }
  }
  const numbers = normalized.match(/\d+/g);
  if (numbers) {
    for (const num of numbers) {
      if (PORTS.includes(num)) {
        return num;
      }
    }
  }
  return null;
}

function detectProtocol(text) {
  const normalized = normalizeText(text);
  for (const [protocol, keywords] of PROTOCOL_MAP) {
    for (const keyword of keywords) {
      if (normalized.includes(keyword)) {
        return protocol;
      }
    }
  }
  for (const protocol of PROTOCOLS) {
    if (normalized.includes(protocol)) {
      return protocol;
    }
  }
  return null;
}

function detectClient(text) {
  const normalized = normalizeText(text);
  for (const [client, keywords] of CLIENT_MAP) {
    for (const keyword of keywords) {
      if (normalized.includes(keyword)) {
        return client;
      }
    }
  }
  return null;
}

function detectOS(text) {
  const normalized = normalizeText(text);
  for (const [os, keywords] of OS_MAP) {
    for (const keyword of keywords) {
      if (normalized.includes(keyword)) {
        return os;
      }
    }
  }
  return null;
}

function detectQuickClient(text) {
  const normalized = normalizeText(text);
  const words = normalized.split(/\s+/);
  if (words.length !== 1) return null;
  const word = words[0];
  for (const [client, keywords] of CLIENT_MAP) {
    for (const keyword of keywords) {
      if (word === keyword) {
        return client;
      }
    }
  }
  return null;
}

function parseUserRequest(text) {
  const normalized = normalizeText(text);
  let format = detectFormat(normalized);
  const client = detectClient(normalized);
  if (!format && client) {
    const config = CLIENT_CONFIG[client];
    if (config) {
      format = config.format;
    }
  }
  const result = {
    intent: detectIntent(normalized),
    format: format,
    source: detectSource(normalized),
    count: detectCount(normalized),
    port: detectPort(normalized),
    protocol: detectProtocol(normalized),
    client: client,
    os: detectOS(normalized)
  };
  return result;
}

function processNaturalLanguage(text) {
  const parsed = parseUserRequest(text);
  const missing = [];
  if (!parsed.format && parsed.intent !== 'help' && parsed.intent !== 'panel' && parsed.intent !== 'channel' && parsed.intent !== 'start' && parsed.intent !== 'back' && parsed.intent !== 'download_client') {
    missing.push('فرمت');
  }
  if (parsed.intent === 'subscription' || parsed.intent === 'port_subscription' || parsed.intent === 'protocol_subscription') {
    if (!parsed.source) {
      missing.push('منبع');
    }
    if (parsed.intent === 'subscription' && !parsed.protocol) {
      parsed.protocol = 'ALL';
    }
    if (parsed.intent === 'port_subscription' && !parsed.port) {
      missing.push('پورت');
    }
    if (parsed.intent === 'protocol_subscription' && !parsed.protocol) {
      missing.push('پروتکل');
    }
  }
  if (parsed.intent === 'download_client' && !parsed.client) {
    missing.push('کلاینت');
  }
  return { parsed, missing };
}

async function sendRequest(method, payload) {
  const url = `https://api.telegram.org/bot${CONFIG.BOT_TOKEN}/${method}`;
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return response.json();
}

async function sendMessage(chatId, text, keyboard = null) {
  const payload = {
    chat_id: chatId,
    text: text,
    parse_mode: "HTML",
  };
  if (keyboard) payload.reply_markup = keyboard;
  return sendRequest("sendMessage", payload);
}

async function editMessage(chatId, messageId, text, keyboard = null) {
  const payload = {
    chat_id: chatId,
    message_id: messageId,
    text: text,
    parse_mode: "HTML",
  };
  if (keyboard) payload.reply_markup = keyboard;
  return sendRequest("editMessageText", payload);
}

async function answerCallback(id, text = "") {
  return sendRequest("answerCallbackQuery", {
    callback_query_id: id,
    text: text,
  });
}

function makeKeyboard(rows) {
  return {
    inline_keyboard: rows.map(row =>
      row.map(btn => {
        if (btn.url) {
          return {
            text: btn.text,
            url: btn.url,
          };
        }
        return {
          text: btn.text,
          callback_data: btn.data,
        };
      })
    ),
  };
}

function backBtn(data = "menu_main") {
  return [{ text: "⬅️ بازگشت", data: data }];
}

function subscriptionConfirmKeyboard(backData = "menu_main") {
  return makeKeyboard([
    [
      { text: "📄 ارسال Subscription", data: "sub_send" }
    ],
    backBtn(backData)
  ]);
}

function mainMenu() {
  return makeKeyboard([
    [
      { text: "📄 TXT", data: "fmt|txt" },
      { text: "📦 SingBox", data: "fmt|json" },
      { text: "🛡 ClashMeta", data: "fmt|yaml" },
    ],
    [
      { text: "🧩 پروتکل‌ها", data: "proto_menu" },
      { text: "🔢 تفکیک پورت", data: "port_menu" },
    ],
    [
      { text: "🧠 SmartConfigMixer", data: "feature|smart" },
      { text: "⚙️ optimizeConfigs", data: "feature|optimize" },
    ],
    [{ text: "🛡️ Security", data: "security_menu" }],
    [{ text: "⚡ لینک سریع", data: "quick_help" }],
    [{ text: "ℹ️ راهنما", data: "help" }],
  ]);
}

function sourceMenu(prefix) {
  const buttons = SOURCES.map(s => ({
    text: s.label,
    data: `${prefix}|${s.id}`,
  }));
  const rows = [];
  for (let i = 0; i < buttons.length; i += 2) {
    rows.push(buttons.slice(i, i + 2));
  }
  rows.push(backBtn());
  return makeKeyboard(rows);
}

function countMenu(prefix) {
  const buttons = COUNTS.map(c => ({
    text: c === "ALL" ? "♾ ALL" : c,
    data: `${prefix}|${c}`,
  }));
  const rows = [];
  for (let i = 0; i < buttons.length; i += 3) {
    rows.push(buttons.slice(i, i + 3));
  }
  rows.push(backBtn());
  return makeKeyboard(rows);
}

function portFormatMenu() {
  return makeKeyboard([
    [
      { text: "📄 TXT", data: "portfmt|txt" },
      { text: "📦 SingBox", data: "portfmt|json" },
      { text: "🛡 ClashMeta", data: "portfmt|yaml" },
    ],
    backBtn(),
  ]);
}

function portMenu(prefix) {
  const buttons = PORTS.map(port => ({
    text:
      port === "ALL"
        ? "♾ ALL"
        : port === "other"
        ? "📂 Other"
        : port,
    data: `${prefix}|${port}`,
  }));
  const rows = [];
  for (let i = 0; i < buttons.length; i += 3) {
    rows.push(buttons.slice(i, i + 3));
  }
  rows.push(backBtn());
  return makeKeyboard(rows);
}

function protocolFormatMenu() {
  return makeKeyboard([
    [
      { text: "📄 TXT", data: "protofmt|txt" },
      { text: "📦 SingBox", data: "protofmt|json" },
      { text: "🛡 ClashMeta", data: "protofmt|yaml" },
    ],
    backBtn(),
  ]);
}

function securityFormatMenu() {
  return makeKeyboard([
    [
      { text: "📄 Security TXT", data: "securityfmt|txt" },
      { text: "📦 Security JSON", data: "securityfmt|json" },
      { text: "🛡 Security YAML", data: "securityfmt|yaml" },
    ],
    backBtn(),
  ]);
}

function securityProtocolMenu(prefix) {
  const buttons = SECURITY_PROTOCOLS.map(protocol => ({
    text: protocol === "ALL" ? "♾ ALL" : protocol.toUpperCase(),
    data: `${prefix}|${protocol}`,
  }));
  const rows = [];
  for (let i = 0; i < buttons.length; i += 3) {
    rows.push(buttons.slice(i, i + 3));
  }
  rows.push(backBtn("security_menu"));
  return makeKeyboard(rows);
}

function featureFormatMenu(feature) {
  return makeKeyboard([
    [
      { text: "📄 TXT", data: `featurefmt|${feature}|txt` },
      { text: "📦 JSON", data: `featurefmt|${feature}|json` },
      { text: "🛡 YAML", data: `featurefmt|${feature}|yaml` },
    ],
    backBtn(),
  ]);
}

function protocolSourceMenu(prefix) {
  const buttons = SOURCES.map(s => ({
    text: s.label,
    data: `${prefix}|${s.id}`,
  }));
  const rows = [];
  for (let i = 0; i < buttons.length; i += 2) {
    rows.push(buttons.slice(i, i + 2));
  }
  rows.push(backBtn("proto_menu"));
  return makeKeyboard(rows);
}

function protocolMenu(prefix, protocols = PROTOCOLS) {
  const buttons = protocols.map(protocol => ({
    text: protocol === "ALL" ? "♾ ALL" : protocol.toUpperCase(),
    data: `${prefix}|${protocol}`,
  }));
  const rows = [];
  for (let i = 0; i < buttons.length; i += 3) {
    rows.push(buttons.slice(i, i + 3));
  }
  rows.push(backBtn("proto_menu"));
  return makeKeyboard(rows);
}

function protocolCountMenu(prefix) {
  const buttons = COUNTS.map(c => ({
    text: c === "ALL" ? "♾ ALL" : c,
    data: `${prefix}|${c}`,
  }));
  const rows = [];
  for (let i = 0; i < buttons.length; i += 3) {
    rows.push(buttons.slice(i, i + 3));
  }
  rows.push(backBtn("proto_menu"));
  return makeKeyboard(rows);
}

function membershipMenu() {
  return makeKeyboard([
    [{ text: "📢 عضویت در کانال", url: `https://t.me/${CONFIG.CHANNEL_USERNAME.replace("@", "")}` }],
    [{ text: "✅ بررسی عضویت", data: "check_mem" }],
  ]);
}

async function checkMember(userId) {
  try {
    const result = await sendRequest("getChatMember", {
      chat_id: CONFIG.CHANNEL_ID,
      user_id: userId,
    });
    if (!result.ok) return false;
    return ["member", "administrator", "creator"].includes(result.result.status);
  } catch {
    return false;
  }
}

function normalizeCommand(text) {
  if (!text) return "";
  let cmd = text.trim().toLowerCase();
  cmd = cmd.replace(/\s+/g, " ");
  cmd = cmd.replace(/^\//, "");
  cmd = cmd.replace(/@[a-zA-Z0-9_]+$/, "");
  return cmd.trim();
}

function getCommand(text) {
  const cmd = normalizeCommand(text);
  const map = {
    "start": "start",
    "شروع": "start",
    "استارت": "start",
    "home": "start",
    "menu": "start",
    "منو": "start",
    "help": "help",
    "راهنما": "help",
    "کمک": "help",
    "?": "help",
    "txt": "txt",
    "text": "txt",
    "json": "json",
    "singbox": "json",
    "sb": "json",
    "yaml": "yaml",
    "clash": "yaml",
    "clashmeta": "yaml",
    "port": "port",
    "ports": "port",
    "پورت": "port",
    "telegram": "telegram",
    "تلگرام": "telegram",
    "github": "github",
    "گیتهاب": "github",
    "گیت": "github",
    "combined": "combined",
    "mix": "combined",
    "ترکیبی": "combined",
    "channel": "channel",
    "کانال": "channel",
    "protocol": "protocol",
    "پروتکل": "protocol",
    "security": "security",
    "امنیتی": "security",
    "سکیوریتی": "security",
    "back": "back",
    "بازگشت": "back"
  };
  return map[cmd] || cmd;
}

function setUserState(userId, state, data = {}) {
  const current = USER_STATE.get(userId) || {};
  USER_STATE.set(userId, {
    ...current,
    ...data,
    state: state,
    lastActivity: Date.now()
  });
}

function getUserState(userId) {
  const state = USER_STATE.get(userId);
  if (!state) {
    return { state: "idle" };
  }
  const now = Date.now();
  if (now - state.lastActivity > 30 * 60 * 1000) {
    USER_STATE.delete(userId);
    return { state: "idle" };
  }
  return state;
}

function clearUserState(userId) {
  USER_STATE.delete(userId);
}

function getHelpText() {
  let text = "ℹ️ <b>راهنمای استفاده از ربات</b>\n\n";
  text += "📋 <b>راه‌های دریافت کانفیگ:</b>\n";
  text += "1️⃣ استفاده از دکمه‌های شیشه‌ای\n";
  text += "2️⃣ تایپ دستی (مثال‌ها):\n\n";
  text += "📥 <b>نمونه درخواست‌ها:</b>\n";
  text += "• ساب vless تلگرام برای ویتوری\n";
  text += "• ساب vmess گیتهاب برای هیدیفای\n";
  text += "• ساب trojan کلش متا تلگرام\n";
  text += "• ساب ALL سینگ باکس ترکیبی\n";
  text += "• ساب vless تلگرام برای ویتوری\n";
  text += "• کانفیگ vmess گیتهاب برای هیدیفای\n";
  text += "• کانفیگ trojan کلش متا\n";
  text += "• کانفیگ پورت 443\n";
  text += "• دانلود هیدیفای\n";
  text += "• دانلود نکوباکس\n";
  text += "• دانلود کلش متا\n";
  text += "• دانلود کارینگ\n\n";
  text += "🧠 <b>قابلیت‌های ویژه:</b>\n";
  text += "SmartConfigMixer و optimizeConfigs در فرمت‌های TXT، JSON و YAML\n\n";
  text += "🧩 <b>پروتکل‌های پشتیبانی‌شده:</b>\n";
  text += "ALL • VLESS • VMESS • TROJAN • SS • HYSTERIA • HYSTERIA2 • TUIC • WIREGUARD • OTHER\n\n";
  text += "⚡ <b>لینک سریع</b>\n";
  text += "برای دریافت سریع Subscription فقط نام برنامه را بنویسید.\n";
  text += "💡 با لمس هر نام، همان نام کپی می‌شود.\n\n";
  text += "نمونه‌ها:\n";
  text += "هیدیفای\n";
  text += "ویتوری\n";
  text += "نکوباکس\n";
  text += "v2rayN\n";
  text += "Nekoray\n";
  text += "سینگ\n";
  text += "کلش متا\n";
  text += "کارینگ\n";
  text += "فاکسری\n";
  text += "شادوراکت\n";
  text += "Streisand\n\n";
  text += "خروجی‌ها:\n";
  text += "Hiddify → TXT + Combined + ALL\n";
  text += "V2RayNG → TXT + Combined + ALL\n";
  text += "NekoBox → TXT + Combined + ALL\n";
  text += "v2rayN → TXT + Combined + ALL\n";
  text += "Nekoray → TXT + Combined + ALL\n";
  text += "SingBox → JSON + Combined + ALL\n";
  text += "Streisand → JSON + Combined + ALL\n";
  text += "ClashMeta → YAML + Combined + ALL\n";
  text += "Karing → YAML + Combined + ALL\n";
  text += "FoXray → YAML + Combined + ALL\n";
  text += "Shadowrocket → YAML + Combined + ALL\n";
  text += "FairVPN → YAML + Combined + ALL\n";
  text += "V2Box → YAML + Combined + ALL\n\n";
  text += "🤖 فقط کافیست درخواست خود را به زبان فارسی یا انگلیسی تایپ کنید؛ ربات به‌صورت هوشمند منظور شما را تشخیص می‌دهد.\n\n";
  text += "---\n\n";
  text += "🔢 <b>تفکیک پورت:</b>\n";
  text += "می‌توانید کانفیگ‌ها را بر اساس پورت دریافت کنید.\n\n";
  text += "📢 <b>کانال:</b>\n";
  text += "عضویت در کانال رسمی.\n\n---\n\n";
  text += "🐙 <b>پروژه متن‌باز آریستا:</b>\n";
  text += "⭐️ با <b><a href=\"https://github.com/aristateam/AristaPanel\">مشارکت در مخزن گیت‌هاب</a></b> و دادن ⭐️ ستاره، به بهبود و توسعه این پروژه کمک کنید. کد منبع در دسترس شماست!\n\n";
  text += "📱 <b>دانلود کلاینت‌های پشتیبانی‌شده</b> ⬇️\n";
  text += "💡 برای دانلود آخرین نسخه، روی نام هر کلاینت کلیک کنید.\n\n";
  CLIENTS.forEach(c => {
    const osList = c.os.split(" • ");
    text += `\n• <blockquote><a href="${c.url}">${c.name}</a></blockquote> (${osList.join(" • ")})`;
  });
  return text;
}

function getQuickHelpText() {
  return "⚡ <b>لینک سریع</b>\n\n" +
    "فقط نام برنامه را ارسال کنید.\n" +
    "💡 با لمس هر نام، همان نام کپی می‌شود.\n\n" +
    "مثال‌ها:\n" +
    "<code>هیدیفای</code>\n" +
    "<code>ویتوری</code>\n" +
    "<code>نکوباکس</code>\n" +
    "<code>v2rayN</code>\n" +
    "<code>Nekoray</code>\n" +
    "<code>سینگ</code>\n" +
    "<code>clashmeta</code>\n" +
    "<code>کارینگ</code>\n" +
    "<code>فاکسری</code>\n" +
    "<code>شادوراکت</code>\n" +
    "<code>Streisand</code>\n\n" +
    "ربات بدون هیچ سؤال اضافه بهترین لینک را ارسال می‌کند.";
}

async function sendSubscription(chatId, subscriptionLink) {
  try {
    const qrUrl =
      `https://quickchart.io/qr` +
      `?size=1000` +
      `&text=${encodeURIComponent(subscriptionLink)}` +
      `&dark=${encodeURIComponent("#1E40AF")}` +
      `&light=${encodeURIComponent("#FFFFFF")}` +
      `&margin=4` +
      `&errorCorrection=H`;

    const payload = {
      chat_id: chatId,
      photo: qrUrl,
      caption: `✅ Subscription\n\n<pre>${subscriptionLink}</pre>`,
      parse_mode: "HTML"
    };

    const result = await sendRequest("sendPhoto", payload);

    if (result.ok) {
      await sendMessage(
        chatId,
        "✅ Subscription با موفقیت ارسال شد.",
        makeKeyboard([backBtn()])
      );
    } else {
      await sendMessage(
        chatId,
        `❌ خطا در ارسال Subscription\n\n${result.description || "unknown error"}`,
        makeKeyboard([backBtn()])
      );
    }

    return result;

  } catch (error) {
    console.error("[SEND_SUBSCRIPTION_ERROR]", {
      message: error.message,
      stack: error.stack
    });

    await sendMessage(
      chatId,
      "❌ خطا در تولید QR Code. لطفاً دوباره تلاش کنید.",
      makeKeyboard([backBtn()])
    );

    return null;
  }
}

async function showSubscriptionConfirm(chatId, subscriptionLink, backData = "menu_main", infoText = "") {
  if (!subscriptionLink) {
    await sendMessage(
      chatId,
      "❌ لینک مورد نظر یافت نشد. لطفاً دوباره تلاش کنید.",
      mainMenu()
    );
    return;
  }

  setUserState(
    chatId,
    "waiting_subscription_confirm",
    {
      subscriptionLink: subscriptionLink,
      backData: backData
    }
  );

  let message = "✅ Subscription آماده است.\n\n";
  if (infoText) {
    message += infoText + "\n\n";
  }
  message += "برای دریافت، روی دکمه زیر بزنید.";

  await sendMessage(
    chatId,
    message,
    subscriptionConfirmKeyboard(backData)
  );
}

function countConfigsInContent(content, format) {
  if (!content) return 0;
  const trimmed = content.trim();
  if (!trimmed) return 0;
  
  if (format === 'txt') {
    const lines = trimmed.split('\n').filter(line => {
      const cleanLine = line.trim();
      return cleanLine && !cleanLine.startsWith('#') && !cleanLine.startsWith('//') && cleanLine.length > 10;
    });
    return lines.length;
  }
  
  if (format === 'json') {
    try {
      const data = JSON.parse(trimmed);
      
      // اگر داده آرایه باشد
      if (Array.isArray(data)) {
        return data.filter(item => item && typeof item === 'object').length;
      }
      
      // اگر داده آبجکت باشد
      if (data && typeof data === 'object') {
        // چک کردن ساختارهای رایج JSON
        // 1. ساختار { "proxies": [...] }
        if (data.proxies && Array.isArray(data.proxies)) {
          return data.proxies.filter(proxy => proxy && typeof proxy === 'object').length;
        }
        // 2. ساختار { "outbounds": [...] }
        if (data.outbounds && Array.isArray(data.outbounds)) {
          return data.outbounds.filter(outbound => outbound && typeof outbound === 'object').length;
        }
        // 3. ساختار { "inbounds": [...] }
        if (data.inbounds && Array.isArray(data.inbounds)) {
          return data.inbounds.filter(inbound => inbound && typeof inbound === 'object').length;
        }
        // 4. ساختار { "servers": [...] }
        if (data.servers && Array.isArray(data.servers)) {
          return data.servers.filter(server => server && typeof server === 'object').length;
        }
        // 5. ساختار { "configs": [...] }
        if (data.configs && Array.isArray(data.configs)) {
          return data.configs.filter(config => config && typeof config === 'object').length;
        }
        // 6. ساختار { "subscriptions": [...] }
        if (data.subscriptions && Array.isArray(data.subscriptions)) {
          return data.subscriptions.filter(sub => sub && typeof sub === 'object').length;
        }
        // 7. اگر کلیدهای اصلی پروکسی باشند
        const keys = Object.keys(data);
        const proxyKeys = keys.filter(key => {
          const value = data[key];
          return value && typeof value === 'object' && !Array.isArray(value) && 
                 (key.includes('proxy') || key.includes('server') || key.includes('outbound') || 
                  key.includes('inbound') || key.includes('config') || key.includes('subscription'));
        });
        if (proxyKeys.length > 0) {
          return proxyKeys.length;
        }
        // 8. اگر هیچ ساختار خاصی نبود، تعداد کلیدهای آبجکت را بشمار
        return Object.keys(data).filter(key => {
          const value = data[key];
          return value && typeof value === 'object' && !Array.isArray(value);
        }).length;
      }
      return 0;
    } catch (e) {
      console.error('JSON Parse Error:', e);
      return 0;
    }
  }
  
  if (format === 'yaml') {
    const lines = trimmed.split('\n').filter(line => {
      const cleanLine = line.trim();
      if (!cleanLine) return false;
      if (cleanLine.startsWith('#')) return false;
      if (cleanLine.startsWith('---')) return false;
      if (cleanLine.startsWith('...')) return false;
      return true;
    });
    let proxyCount = 0;
    let inProxies = false;
    let currentIndent = -1;
    
    for (const line of lines) {
      const trimmedLine = line.trim();
      if (!trimmedLine) continue;
      
      if (trimmedLine.startsWith('proxies:') || trimmedLine.includes('proxies:')) {
        inProxies = true;
        currentIndent = line.search(/\S/);
        continue;
      }
      
      if (inProxies) {
        const indent = line.search(/\S/);
        if (indent <= currentIndent && line.trim() && !line.trim().startsWith('#')) {
          inProxies = false;
          continue;
        }
        if (indent > currentIndent && line.trim() && !line.trim().startsWith('-')) {
          continue;
        }
        if (line.trim().startsWith('-') && line.trim().length > 2) {
          proxyCount++;
        }
      }
    }
    
    if (proxyCount > 0) return proxyCount;
    
    const proxyLines = lines.filter(line => {
      const cleanLine = line.trim();
      return cleanLine.startsWith('- ') && cleanLine.length > 3;
    });
    return proxyLines.length > 0 ? proxyLines.length : Math.floor(lines.length / 3);
  }
  
  return 0;
}

const INVENTORY_CACHE = new Map();
const CACHE_TTL = 5 * 60 * 1000;

async function getProtocolInventory(format, source, protocol) {
  if (!isValidFormat(format) || !isValidSource(source) || !isValidProtocol(protocol)) {
    return null;
  }
  
  const cacheKey = `${format}|${source}|${protocol}`;
  const cached = INVENTORY_CACHE.get(cacheKey);
  if (cached && (Date.now() - cached.timestamp) < CACHE_TTL) {
    return cached.data;
  }
  
  const allLink = await buildProtocolSubscriptionUrl(format, source, protocol, 'ALL');
  if (!allLink) return null;
  
  try {
    const response = await fetch(allLink);
    if (!response.ok) {
      return null;
    }
    
    const content = await response.text();
    const totalCount = countConfigsInContent(content, format);
    
    const counts = {};
    for (const count of COUNTS) {
      if (count === 'ALL') {
        counts[count] = totalCount;
        continue;
      }
      
      const countLink = await buildProtocolSubscriptionUrl(format, source, protocol, count);
      if (countLink) {
        try {
          const countResponse = await fetch(countLink, { method: 'HEAD' });
          if (countResponse.ok) {
            const countContentResponse = await fetch(countLink);
            if (countContentResponse.ok) {
              const countContent = await countContentResponse.text();
              const actualCount = countConfigsInContent(countContent, format);
              // فقط اگه تعداد واقعی با تعداد درخواستی مطابقت داشت یا بیشتر بود، ذخیره کن
              if (actualCount > 0) {
                counts[count] = actualCount;
              } else {
                // اگه تعداد 0 بود، سعی کن با HEAD چک کنی که فایل وجود داره
                counts[count] = parseInt(count);
              }
            } else {
              counts[count] = 0;
            }
          } else {
            counts[count] = 0;
          }
        } catch (e) {
          console.error(`Error checking count ${count}:`, e);
          counts[count] = 0;
        }
      } else {
        counts[count] = 0;
      }
    }
    
    const inventory = {
      totalCount: totalCount,
      counts: counts,
      allLink: allLink
    };
    
    INVENTORY_CACHE.set(cacheKey, {
      data: inventory,
      timestamp: Date.now()
    });
    
    return inventory;
  } catch (e) {
    console.error('Error getting inventory:', e);
    return null;
  }
}

async function resolveProtocolSubscription(format, source, protocol, requestedCount) {
  if (!isValidFormat(format) || !isValidSource(source) || !isValidProtocol(protocol)) {
    return null;
  }
  
  if (requestedCount === 'ALL') {
    const link = await getProtocolLink(format, source, protocol, 'ALL');
    if (!link) return null;
    return {
      link: link,
      requestedCount: 'ALL',
      actualCount: null,
      usedCount: 'ALL',
      fallbackToAll: false
    };
  }
  
  const inventory = await getProtocolInventory(format, source, protocol);
  if (!inventory) {
    const fallbackLink = await getProtocolLink(format, source, protocol, 'ALL');
    if (!fallbackLink) return null;
    return {
      link: fallbackLink,
      requestedCount: requestedCount,
      actualCount: null,
      usedCount: 'ALL',
      fallbackToAll: true
    };
  }
  
  const requestedAvailable = inventory.counts[requestedCount] || 0;
  const totalAvailable = inventory.totalCount || 0;
  
  // برای JSON، اگه فایل با تعداد درخواستی وجود داشته باشه (حتی اگه countConfigsInContent صفر برگردونه)
  // سعی کن با HEAD چک کنی
  if (requestedAvailable <= 0) {
    // سعی کن با HEAD چک کنی که فایل وجود داره
    const countLink = await buildProtocolSubscriptionUrl(format, source, protocol, requestedCount);
    if (countLink) {
      try {
        const headResponse = await fetch(countLink, { method: 'HEAD' });
        if (headResponse.ok) {
          // فایل وجود داره، پس از اون استفاده کن
          return {
            link: countLink,
            requestedCount: requestedCount,
            actualCount: requestedAvailable,
            usedCount: requestedCount,
            fallbackToAll: false
          };
        }
      } catch (e) {
        console.error('Error checking count file:', e);
      }
    }
  }
  
  if (requestedAvailable > 0 && requestedAvailable >= parseInt(requestedCount)) {
    const link = await getProtocolLink(format, source, protocol, requestedCount);
    if (link) {
      return {
        link: link,
        requestedCount: requestedCount,
        actualCount: requestedAvailable,
        usedCount: requestedCount,
        fallbackToAll: false
      };
    }
  }
  
  if (totalAvailable > 0) {
    const fallbackLink = inventory.allLink;
    if (fallbackLink) {
      return {
        link: fallbackLink,
        requestedCount: requestedCount,
        actualCount: requestedAvailable,
        usedCount: 'ALL',
        fallbackToAll: true
      };
    }
  }
  
  const fallbackLink = await getProtocolLink(format, source, protocol, 'ALL');
  if (fallbackLink) {
    return {
      link: fallbackLink,
      requestedCount: requestedCount,
      actualCount: requestedAvailable,
      usedCount: 'ALL',
      fallbackToAll: true
    };
  }
  
  return null;
}

async function processTextCommand(chatId, userId, text) {
  const cmd = getCommand(text);
  const state = getUserState(userId);

  if (cmd === "security" || cmd === "امنیتی" || cmd === "سکیوریتی") {
    await sendMessage(chatId, "🛡️ <b>اشتراک‌های Security</b>\\n\\nفرمت خروجی را انتخاب کنید:", securityFormatMenu());
    return true;
  }

  const quickClient = detectQuickClient(text);
  if (quickClient) {
    const link = getQuickLink(quickClient);
    if (link) {
      const config = CLIENT_CONFIG[quickClient];
      const displayName = config ? config.displayName : quickClient.charAt(0).toUpperCase() + quickClient.slice(1);
      await showSubscriptionConfirm(
        chatId,
        link,
        "menu_main"
      );
      return true;
    }
  }

  const nlpResult = processNaturalLanguage(text);
  const parsed = nlpResult.parsed;
  const missing = nlpResult.missing;

  if (parsed.intent === 'start' || parsed.intent === 'menu') {
    await startHandler(chatId);
    return true;
  }

  if (parsed.intent === 'help') {
    await sendMessage(chatId, getHelpText(), makeKeyboard([backBtn()]));
    return true;
  }

  if (parsed.intent === 'channel') {
    const url = `https://t.me/${CONFIG.CHANNEL_USERNAME.replace("@", "")}`;
    await sendMessage(chatId, `📢 <b>کانال رسمی آریستا</b>\n\n${url}`, makeKeyboard([
      [{ text: "📢 عضویت در کانال", url: url }],
      [backBtn()]
    ]));
    return true;
  }

  if (parsed.intent === 'back') {
    clearUserState(userId);
    await sendMessage(chatId, getWelcomeText(false), mainMenu());
    return true;
  }

  if (parsed.intent === 'download_client') {
    let response = "📱 <b>کلاینت‌های پشتیبانی‌شده:</b>\n\n";
    if (parsed.client) {
      const clientMap = {
        'v2rayng': 'V2rayNG',
        'hiddify': 'Hiddify',
        'nekobox': 'NekoBox',
        'singbox': 'SingBox',
        'clashmeta': 'ClashMeta',
        'v2rayn': 'v2rayN',
        'nekoray': 'Nekoray',
        'streisand': 'Streisand',
        'shadowrocket': 'Shadowrocket',
        'fairvpn': 'FairVPN',
        'v2box': 'V2Box',
        'foxray': 'FoXray',
        'karing': 'Karing'
      };
      const clientName = clientMap[parsed.client];
      if (clientName) {
        const client = CLIENTS.find(c => c.name.toLowerCase() === clientName.toLowerCase());
        if (client) {
          response = `📱 <b>${client.name}</b>\n\n`;
          response += `🖥 سیستم‌عامل: ${client.os}\n`;
          response += `🔗 <a href="${client.url}">لینک دانلود</a>`;
          await sendMessage(chatId, response, makeKeyboard([backBtn()]));
          return true;
        }
      }
    }
    CLIENTS.forEach(c => {
      const osList = c.os.split(" • ");
      response += `\n• <blockquote><a href="${c.url}">${c.name}</a></blockquote> (${osList.join(" • ")})`;
    });
    await sendMessage(chatId, response, makeKeyboard([backBtn()]));
    return true;
  }

  if (parsed.intent === 'protocol_subscription') {
    if (missing.length > 0) {
      let missingText = "❌ اطلاعات زیر در درخواست شما مشخص نیست:\n";
      missing.forEach(item => {
        missingText += `• ${item}\n`;
      });
      missingText += "\nلطفاً درخواست خود را کامل کنید.\nمثال:\nکانفیگ vmess تلگرام\nساب vless گیتهاب\nاشتراک trojan";
      await sendMessage(chatId, missingText);
      return true;
    }
    const result = await resolveProtocolSubscription(parsed.format, parsed.source, parsed.protocol || 'ALL', 'ALL');
    if (!result || !result.link) {
      await sendMessage(chatId, "❌ لینک مورد نظر یافت نشد. لطفاً دوباره تلاش کنید.", mainMenu());
      return true;
    }
    let infoText = "";
    await showSubscriptionConfirm(chatId, result.link, "proto_menu", infoText);
    return true;
  }

  if (parsed.intent === 'subscription' || parsed.intent === 'port_subscription') {
    if (missing.length > 0) {
      let missingText = "❌ اطلاعات زیر در درخواست شما مشخص نیست:\n";
      missing.forEach(item => {
        missingText += `• ${item}\n`;
      });
      missingText += "\nلطفاً درخواست خود را کامل کنید.\nمثال:\nکانفیگ ۴۰۰ کلش متا تلگرام";
      await sendMessage(chatId, missingText);
      return true;
    }

    if (parsed.intent === 'subscription') {
      const link = getLink(parsed.format, parsed.source, parsed.protocol || 'ALL');
      if (!link) {
        await sendMessage(chatId, "❌ لینک مورد نظر یافت نشد. لطفاً دوباره تلاش کنید.", mainMenu());
        return true;
      }
      await showSubscriptionConfirm(chatId, link, "menu_main");
      return true;
    }

    if (parsed.intent === 'port_subscription') {
      const link = getPortLink(parsed.format, parsed.source, parsed.port);
      if (!link) {
        await sendMessage(chatId, "❌ لینک مورد نظر یافت نشد. لطفاً دوباره تلاش کنید.", mainMenu());
        return true;
      }
      await showSubscriptionConfirm(chatId, link, "port_menu");
      return true;
    }
  }

  if (["سلام", "سلامم", "درود", "hi", "hello"].includes(cmd)) {
    await sendMessage(chatId, getWelcomeText(false), mainMenu());
    return true;
  }

  if (["vpn", "کانفیگ", "config", "subscription"].includes(cmd)) {
    await sendMessage(chatId, "📋 لطفاً نوع خروجی مورد نظر خود را انتخاب کنید:", portFormatMenu());
    return true;
  }

  if (cmd === "port" || cmd === "پورت") {
    await sendMessage(chatId, "🔢 <b>تفکیک پورت</b>\n\nلطفاً نوع خروجی مورد نظر خود را انتخاب کنید:", portFormatMenu());
    return true;
  }

  if (cmd === "protocol" || cmd === "پروتکل") {
    await sendMessage(chatId, "🧩 <b>اشتراک بر اساس پروتکل</b>\n\nلطفاً نوع خروجی مورد نظر خود را انتخاب کنید:", protocolFormatMenu());
    return true;
  }

  if (cmd === "channel" || cmd === "کانال") {
    const url = `https://t.me/${CONFIG.CHANNEL_USERNAME.replace("@", "")}`;
    await sendMessage(chatId, `📢 <b>کانال رسمی آریستا</b>\n\n${url}`, makeKeyboard([
      [{ text: "📢 عضویت در کانال", url: url }],
      [backBtn()]
    ]));
    return true;
  }

  if (state.state === "waiting_source") {
    if (!["telegram", "github", "combined"].includes(cmd)) {
      await sendMessage(chatId, "❌ لطفاً یکی از گزینه‌های زیر را وارد کنید:\n📡 Telegram\n🐙 GitHub\n⚡ Combined");
      return true;
    }
    setUserState(userId, "waiting_subscription_protocol", { format: state.format, source: cmd });
    await sendMessage(chatId, "🧩 پروتکل مورد نظر را انتخاب کنید:\nALL VLESS VMESS TROJAN SS HYSTERIA HYSTERIA2 TUIC WIREGUARD OTHER");
    return true;
  }

  if (state.state === "waiting_subscription_protocol") {
    const protocol = cmd.toUpperCase() === "ALL" ? "ALL" : cmd.toLowerCase();
    if (!isValidProtocol(protocol)) {
      await sendMessage(chatId, "❌ پروتکل معتبر نیست. گزینه‌ها: ALL، VLESS، VMESS، TROJAN، SS، HYSTERIA، HYSTERIA2، TUIC، WIREGUARD، OTHER");
      return true;
    }
    const link = getLink(state.format, state.source, protocol);
    if (!link) {
      await sendMessage(chatId, "❌ لینک مورد نظر یافت نشد. لطفاً دوباره تلاش کنید.", mainMenu());
      clearUserState(userId);
      return true;
    }
    await showSubscriptionConfirm(chatId, link, "menu_main");
    clearUserState(userId);
    return true;
  }

  if (state.state === "waiting_port_source") {
    if (!["telegram", "github", "combined"].includes(cmd)) {
      await sendMessage(chatId, "❌ لطفاً یکی از گزینه‌های زیر را وارد کنید:\n📡 Telegram\n🐙 GitHub\n⚡ Combined");
      return true;
    }
    setUserState(userId, "waiting_port", { format: state.format, source: cmd });
    await sendMessage(chatId, "🔢 پورت مورد نظر را انتخاب کنید:\n80 443 8080 8443 2096 2087 2053 8880 2083 2086 2095 2052 9443 other ALL");
    return true;
  }

  if (state.state === "waiting_port") {
    const portCmd = cmd.toUpperCase();
    const validPorts = PORTS.map(p => p.toUpperCase());
    if (!validPorts.includes(portCmd)) {
      await sendMessage(chatId, "❌ لطفاً یکی از پورت‌های زیر را وارد کنید:\n80 443 8080 8443 2096 2087 2053 8880 2083 2086 2095 2052 9443 other ALL");
      return true;
    }
    const link = getPortLink(state.format, state.source, cmd);
    if (!link) {
      await sendMessage(chatId, "❌ لینک مورد نظر یافت نشد. لطفاً دوباره تلاش کنید.", mainMenu());
      clearUserState(userId);
      return true;
    }
    await showSubscriptionConfirm(chatId, link, "port_menu");
    clearUserState(userId);
    return true;
  }

  if (state.state === "waiting_protocol_source") {
    if (!["telegram", "github", "combined"].includes(cmd)) {
      await sendMessage(chatId, "❌ لطفاً یکی از گزینه‌های زیر را وارد کنید:\n📡 Telegram\n🐙 GitHub\n⚡ Combined");
      return true;
    }
    setUserState(userId, "waiting_protocol", { format: state.format, source: cmd });
    await sendMessage(chatId, "🧩 پروتکل مورد نظر را انتخاب کنید:\nALL VLESS VMESS TROJAN SS HYSTERIA HYSTERIA2 TUIC WIREGUARD OTHER");
    return true;
  }

  if (state.state === "waiting_protocol") {
    const protocolCmd = cmd.toUpperCase();
    const validProtocols = PROTOCOLS.map(p => p.toUpperCase());
    if (!validProtocols.includes(protocolCmd)) {
      await sendMessage(chatId, "❌ لطفاً یکی از پروتکل‌های زیر را وارد کنید:\nALL VLESS VMESS TROJAN SS HYSTERIA HYSTERIA2 TUIC WIREGUARD OTHER");
      return true;
    }
    const selectedProtocol = protocolCmd === "ALL" ? "ALL" : cmd.toLowerCase();
    const result = await resolveProtocolSubscription(state.format, state.source, selectedProtocol, 'ALL');
    if (!result || !result.link) {
      await sendMessage(chatId, "❌ لینک مورد نظر یافت نشد. لطفاً دوباره تلاش کنید.", mainMenu());
      clearUserState(userId);
      return true;
    }
    await showSubscriptionConfirm(chatId, result.link, "proto_menu");
    clearUserState(userId);
    return true;
  }

  if (cmd === "start") {
    await startHandler(chatId);
    return true;
  }

  if (cmd === "txt" || cmd === "json" || cmd === "yaml") {
    setUserState(userId, "waiting_source", { format: cmd });
    await sendMessage(chatId, "📡 لطفاً منبع مورد نظر را انتخاب کنید:\n📡 Telegram\n🐙 GitHub\n⚡ Combined");
    return true;
  }

  if (cmd === "protocol") {
    setUserState(userId, "waiting_protocol_format", {});
    await sendMessage(chatId, "🧩 <b>اشتراک بر اساس پروتکل</b>\n\nلطفاً نوع خروجی مورد نظر را انتخاب کنید:\n/txt\n/json\n/yaml");
    return true;
  }

  if (["telegram", "github", "combined"].includes(cmd)) {
    if (state.state !== "idle" && state.state !== "waiting_source" && state.state !== "waiting_port_source" && state.state !== "waiting_protocol_source") {
      await sendMessage(chatId, "❌ لطفاً دستور را کامل کنید یا از دکمه‌ها استفاده کنید.", mainMenu());
      clearUserState(userId);
      return true;
    }
    await sendMessage(chatId, "❌ لطفاً ابتدا نوع فرمت را انتخاب کنید:\n/txt\n/json\n/yaml\nسپس منبع را وارد کنید.");
    return true;
  }

  if (cmd === "back") {
    clearUserState(userId);
    await sendMessage(chatId, getWelcomeText(false), mainMenu());
    return true;
  }

  const isNumber = !isNaN(cmd) && cmd !== "";
  if (isNumber || ["all", "other"].includes(cmd)) {
    await sendMessage(chatId, "❌ لطفاً ابتدا نوع فرمت و منبع را انتخاب کنید.\nمثال:\n/txt\ntelegram\nvless");
    return true;
  }

  await sendMessage(chatId, "❌ دستور شناخته نشد. دستورات موجود:\n/start\n/menu\n/help\n/txt\n/json\n/yaml\n/port\n/protocol\n/channel");
  return true;
}

async function startHandler(chatId, msgId = null) {
  const isMember = await checkMember(chatId);
  if (!isMember) {
    return sendMessage(
      chatId,
      "❌ برای استفاده از خدمات ربات، عضو کانال ما شوید.\n\n💫 حمایت شما باعث پیشرفت ماست.\n\nپس از عضویت روی دکمه زیر بزنید.",
      membershipMenu()
    );
  }
  return sendMessage(chatId, getWelcomeText(true), mainMenu());
}

async function callbackHandler(query) {
  const { id, from, data, message } = query;
  const chatId = message.chat.id;
  const msgId = message.message_id;
  const userId = from.id;

  if (data !== "check_mem" && data !== "menu_main" && data !== "port_menu" && data !== "proto_menu" && data !== "quick_help") {
    const isMember = await checkMember(userId);
    if (!isMember) {
      await answerCallback(id, "❌ شما عضو کانال نیستید!", true);
      return editMessage(
        chatId,
        msgId,
        "❌ برای استفاده از ربات ابتدا عضو کانال شوید.\n📢 @aristapanel\nپس از عضویت روی دکمه زیر بزنید.",
        membershipMenu()
      );
    }
  }

  await answerCallback(id);

  if (data === "menu_main") {
    clearUserState(userId);
    return editMessage(
      chatId,
      msgId,
      getWelcomeText(false),
      mainMenu()
    );
  }

  if (data === "port_menu") {
    return editMessage(
      chatId,
      msgId,
      "🔢 <b>تفکیک پورت</b>\n\nلطفاً نوع خروجی مورد نظر خود را انتخاب کنید:",
      portFormatMenu()
    );
  }

  if (data === "proto_menu") {
    return editMessage(
      chatId,
      msgId,
      "🧩 <b>اشتراک بر اساس پروتکل</b>\n\nلطفاً نوع خروجی مورد نظر خود را انتخاب کنید:",
      protocolFormatMenu()
    );
  }

  if (data === "quick_help") {
    return editMessage(
      chatId,
      msgId,
      getQuickHelpText(),
      makeKeyboard([backBtn()])
    );
  }

  if (data === "security_menu") {
    return editMessage(chatId, msgId, "🛡️ <b>اشتراک‌های Security</b>\\n\\nفرمت خروجی را انتخاب کنید:", securityFormatMenu());
  }

  if (data.startsWith("securityfmt|")) {
    const format = data.split("|")[1];
    if (!isValidFormat(format)) return editMessage(chatId, msgId, "❌ فرمت نامعتبر است.", securityFormatMenu());
    return editMessage(chatId, msgId, "📡 منبع Security را انتخاب کنید:", sourceMenu(`securitysrc|${format}`));
  }

  if (data.startsWith("securitysrc|")) {
    const [, format, source] = data.split("|");
    if (!isValidFormat(format) || !isValidSource(source)) return editMessage(chatId, msgId, "❌ اطلاعات نامعتبر است.", securityFormatMenu());
    return editMessage(chatId, msgId, "🧩 پروتکل Security را انتخاب کنید:", securityProtocolMenu(`securityproto|${format}|${source}`));
  }

  if (data.startsWith("securityproto|")) {
    const [, format, source, protocol] = data.split("|");
    const link = buildSecuritySubscriptionUrl(format, source, protocol);
    if (!link) return editMessage(chatId, msgId, "❌ لینک Security معتبر نیست.", mainMenu());
    setUserState(userId, "waiting_subscription_confirm", { subscriptionLink: link, backData: "security_menu" });
    return editMessage(chatId, msgId, "✅ لینک Security آماده است.\\n\\nبرای دریافت روی دکمه زیر بزنید.", subscriptionConfirmKeyboard("security_menu"));
  }

  if (data.startsWith("feature|")) {
    const feature = data.split("|")[1];
    if (!["smart", "optimize"].includes(feature)) return editMessage(chatId, msgId, "❌ گزینه نامعتبر!", mainMenu());
    return editMessage(chatId, msgId, "📄 فرمت خروجی را انتخاب کنید:", featureFormatMenu(feature));
  }

  if (data.startsWith("featurefmt|")) {
    const [, feature, format] = data.split("|");
    if (!["smart", "optimize"].includes(feature) || !isValidFormat(format)) return editMessage(chatId, msgId, "❌ اطلاعات نامعتبر!", mainMenu());
    return editMessage(chatId, msgId, "📡 منبع را انتخاب کنید:", sourceMenu(`featuresrc|${feature}|${format}`));
  }

  if (data.startsWith("featuresrc|")) {
    const [, feature, format, source] = data.split("|");
    if (!["smart", "optimize"].includes(feature) || !isValidFormat(format) || !isValidSource(source)) return editMessage(chatId, msgId, "❌ اطلاعات نامعتبر!", mainMenu());
    return editMessage(chatId, msgId, "🧩 پروتکل را انتخاب کنید:", protocolMenu(`featureproto|${feature}|${format}|${source}`, FEATURE_PROTOCOLS));
  }

  if (data.startsWith("featureproto|")) {
    const [, feature, format, source, protocol] = data.split("|");
    const link = getFeatureUrl(feature, format, source, protocol);
    if (!link) return editMessage(chatId, msgId, "❌ لینک قابلیت مورد نظر یافت نشد.", mainMenu());
    setUserState(userId, "waiting_subscription_confirm", { subscriptionLink: link, backData: "menu_main" });
    return editMessage(chatId, msgId, "✅ لینک قابلیت آماده است.\n\nبرای دریافت روی دکمه زیر بزنید.", subscriptionConfirmKeyboard("menu_main"));
  }

  if (data === "check_mem") {
    const isMember = await checkMember(userId);
    if (isMember) {
      return editMessage(
        chatId,
        msgId,
        "✅ عضویت شما تأیید شد.\n\n" + getWelcomeText(true),
        mainMenu()
      );
    } else {
      return editMessage(
        chatId,
        msgId,
        "❌ برای استفاده از خدمات ربات، عضو کانال ما شوید.\n\n💫 حمایت شما باعث پیشرفت ماست.\n\nپس از عضویت روی دکمه زیر بزنید.",
        membershipMenu()
      );
    }
  }

  if (data === "sub_send") {
    const state = getUserState(userId);
    if (state.state === "waiting_subscription_confirm" && state.subscriptionLink) {
      await sendSubscription(chatId, state.subscriptionLink);
      clearUserState(userId);
      return editMessage(
        chatId,
        msgId,
        "✅ Subscription ارسال شد.",
        makeKeyboard([backBtn(state.backData || "menu_main")])
      );
    } else {
      return editMessage(
        chatId,
        msgId,
        "❌ لینک معتبری یافت نشد. لطفاً دوباره تلاش کنید.",
        mainMenu()
      );
    }
  }

  if (data.startsWith("fmt|")) {
    const parts = data.split("|");
    const format = parts[1];
    return editMessage(
      chatId,
      msgId,
      "📡 لطفاً منبع مورد نظر را انتخاب کنید:",
      sourceMenu(`src|${format}`)
    );
  }

  if (data.startsWith("src|")) {
    const parts = data.split("|");
    const format = parts[1];
    const source = parts[2];
    return editMessage(
      chatId,
      msgId,
      "🧩 پروتکل مورد نظر را انتخاب کنید:",
      protocolMenu(`subproto|${format}|${source}`)
    );
  }

  if (data.startsWith("subproto|")) {
    const parts = data.split("|");
    const format = parts[1];
    const source = parts[2];
    const protocol = parts[3];
    const link = getLink(format, source, protocol);
    if (!link) return editMessage(chatId, msgId, "❌ لینک مورد نظر یافت نشد. لطفاً دوباره تلاش کنید.", mainMenu());
    setUserState(userId, "waiting_subscription_confirm", { subscriptionLink: link, backData: "menu_main" });
    return editMessage(chatId, msgId, "✅ Subscription آماده است.\n\nبرای دریافت، روی دکمه زیر بزنید.", subscriptionConfirmKeyboard("menu_main"));
  }

  if (data.startsWith("portfmt|")) {
    const parts = data.split("|");
    const format = parts[1];
    return editMessage(
      chatId,
      msgId,
      "📡 لطفاً منبع مورد نظر را انتخاب کنید:",
      sourceMenu(`portsrc|${format}`)
    );
  }

  if (data.startsWith("portsrc|")) {
    const parts = data.split("|");
    const format = parts[1];
    const source = parts[2];
    return editMessage(
      chatId,
      msgId,
      "🔢 پورت مورد نظر را انتخاب کنید:",
      portMenu(`portsel|${format}|${source}`)
    );
  }

  if (data.startsWith("portsel|")) {
    const parts = data.split("|");
    const format = parts[1];
    const source = parts[2];
    const port = parts[3];
    const link = getPortLink(format, source, port);
    if (!link) {
      return editMessage(
        chatId,
        msgId,
        "❌ لینک مورد نظر یافت نشد. لطفاً دوباره تلاش کنید.",
        mainMenu()
      );
    }
    setUserState(userId, "waiting_subscription_confirm", { subscriptionLink: link, backData: "port_menu" });
    return editMessage(
      chatId,
      msgId,
      "✅ Subscription آماده است.\n\nبرای دریافت، روی دکمه زیر بزنید.",
      subscriptionConfirmKeyboard("port_menu")
    );
  }

  if (data.startsWith("protofmt|")) {
    const parts = data.split("|");
    const format = parts[1];
    return editMessage(
      chatId,
      msgId,
      "📡 لطفاً منبع مورد نظر را انتخاب کنید:",
      protocolSourceMenu(`protosrc|${format}`)
    );
  }

  if (data.startsWith("protosrc|")) {
    const parts = data.split("|");
    const format = parts[1];
    const source = parts[2];
    return editMessage(
      chatId,
      msgId,
      "🧩 پروتکل مورد نظر را انتخاب کنید:",
      protocolMenu(`protosel|${format}|${source}`)
    );
  }

  if (data.startsWith("protosel|")) {
    const parts = data.split("|");
    const format = parts[1];
    const source = parts[2];
    const protocol = parts[3];
    const link = await getProtocolLink(format, source, protocol);
    if (!link) return editMessage(chatId, msgId, "❌ لینک مورد نظر یافت نشد. لطفاً دوباره تلاش کنید.", mainMenu());
    setUserState(userId, "waiting_subscription_confirm", { subscriptionLink: link, backData: "proto_menu" });
    return editMessage(chatId, msgId, "✅ Subscription آماده است.\n\nبرای دریافت، روی دکمه زیر بزنید.", subscriptionConfirmKeyboard("proto_menu"));
  }

  if (data.startsWith("protocnt|")) {
    const parts = data.split("|");
    const format = parts[1];
    const source = parts[2];
    const protocol = parts[3];
    const count = parts[4];
    
    if (!isValidFormat(format) || !isValidSource(source) || !isValidProtocol(protocol) || !isValidCount(count)) {
      return editMessage(
        chatId,
        msgId,
        "❌ اطلاعات نامعتبر! لطفاً دوباره تلاش کنید.",
        mainMenu()
      );
    }
    
    const result = await resolveProtocolSubscription(format, source, protocol, count);
    if (!result || !result.link) {
      return editMessage(
        chatId,
        msgId,
        "❌ لینک مورد نظر یافت نشد. لطفاً دوباره تلاش کنید.",
        mainMenu()
      );
    }
    
    let infoText = "";
    if (result.fallbackToAll && result.requestedCount !== 'ALL') {
      infoText = "ℹ️ تعداد درخواستی موجود نبود؛ حداکثر تعداد موجود انتخابی شما در مخزن ارسال خواهد شد.";
    }
    
    setUserState(userId, "waiting_subscription_confirm", { subscriptionLink: result.link, backData: "proto_menu" });
    let message = "✅ Subscription آماده است.\n\n";
    if (infoText) {
      message += infoText + "\n\n";
    }
    message += "برای دریافت، روی دکمه زیر بزنید.";
    return editMessage(
      chatId,
      msgId,
      message,
      subscriptionConfirmKeyboard("proto_menu")
    );
  }

  if (data === "channel") {
    const url = `https://t.me/${CONFIG.CHANNEL_USERNAME.replace("@", "")}`;
    return editMessage(
      chatId,
      msgId,
      `📢 <b>کانال رسمی آریستا</b>\n\n${url}`,
      makeKeyboard([
        [{ text: "📢 عضویت در کانال", url: url }],
        [backBtn()],
      ])
    );
  }

  if (data === "help") {
    return editMessage(
      chatId,
      msgId,
      getHelpText(),
      makeKeyboard([backBtn()])
    );
  }

  return editMessage(
    chatId,
    msgId,
    "❌ گزینه نامعتبر!",
    mainMenu()
  );
}

async function messageHandler(chatId, userId, text, msgId) {
  const handled = await processTextCommand(chatId, userId, text);
  if (handled) return;

  if (text === "/start") {
    return startHandler(chatId, msgId);
  }
  return sendMessage(
    chatId,
    getWelcomeText(false),
    mainMenu()
  );
}

export default {
  async fetch(request) {
    if (request.method !== "POST") {
      return new Response("✅ AriataPanel Bot is running!", { status: 200 });
    }

    try {
      const body = await request.json();

      if (body.message) {
        const chatId = body.message.chat.id;
        const msgId = body.message.message_id;
        const userId = body.message.from.id;
        const text = body.message.text || "";
        await messageHandler(chatId, userId, text, msgId);
      } else if (body.callback_query) {
        await callbackHandler(body.callback_query);
      }

      return new Response("OK", { status: 200 });
    } catch (error) {
      console.error("Error:", error);
      return new Response("Error", { status: 500 });
    }
  },
};
