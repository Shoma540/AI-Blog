import html
import json
import os
import re
from datetime import datetime
from urllib.parse import quote


def esc(value):
    """祭りデータ由来の文字列をHTML本文・属性値に安全に埋め込むためエスケープする。"""
    return html.escape(str(value or ''), quote=True)

# ページタブ・ブックマーク表示用のfavicon（絵文字のインラインSVG、外部ファイル不要）
FAVICON_HREF = "data:image/svg+xml," + quote(
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'>"
    "<text y='.9em' font-size='90'>🎉</text></svg>"
)

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
DOCS_DIR = os.path.join(os.path.dirname(__file__), '..', 'docs')
FESTIVALS_JSON = os.path.join(DATA_DIR, 'festivals.json')
CONFIG_JSON = os.path.join(os.path.dirname(__file__), '..', 'config.json')

# 公開URL。カスタムドメイン確定後は環境変数 SITE_URL で上書きできる（post_instagram.pyと同様の方式）。
SITE_BASE_URL = os.environ.get('SITE_URL', 'https://shoma540.github.io/AI-Blog').rstrip('/')

TRUST_COLORS = {'高': '#2e7d32', '中': '#f9a825', '低': '#c62828'}

# 都道府県ページのgeoメタタグ用（ISO 3166-2:JP）
PREFECTURE_ISO = {
    '北海道': 'JP-01', '青森県': 'JP-02', '岩手県': 'JP-03', '宮城県': 'JP-04',
    '秋田県': 'JP-05', '山形県': 'JP-06', '福島県': 'JP-07', '茨城県': 'JP-08',
    '栃木県': 'JP-09', '群馬県': 'JP-10', '埼玉県': 'JP-11', '千葉県': 'JP-12',
    '東京都': 'JP-13', '神奈川県': 'JP-14', '新潟県': 'JP-15', '富山県': 'JP-16',
    '石川県': 'JP-17', '福井県': 'JP-18', '山梨県': 'JP-19', '長野県': 'JP-20',
    '岐阜県': 'JP-21', '静岡県': 'JP-22', '愛知県': 'JP-23', '三重県': 'JP-24',
    '滋賀県': 'JP-25', '京都府': 'JP-26', '大阪府': 'JP-27', '兵庫県': 'JP-28',
    '奈良県': 'JP-29', '和歌山県': 'JP-30', '鳥取県': 'JP-31', '島根県': 'JP-32',
    '岡山県': 'JP-33', '広島県': 'JP-34', '山口県': 'JP-35', '徳島県': 'JP-36',
    '香川県': 'JP-37', '愛媛県': 'JP-38', '高知県': 'JP-39', '福岡県': 'JP-40',
    '佐賀県': 'JP-41', '長崎県': 'JP-42', '熊本県': 'JP-43', '大分県': 'JP-44',
    '宮崎県': 'JP-45', '鹿児島県': 'JP-46', '沖縄県': 'JP-47',
}

# 画像設定はconfig.jsonから読み込む（post_instagram.pyと共通化）
def load_config():
    if os.path.exists(CONFIG_JSON):
        with open(CONFIG_JSON, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

_config = load_config()
IMAGE_BASE_URL = _config.get('image_base_url', 'https://raw.githubusercontent.com/Shoma540/AI-Blog/main/assets/images')
GENRE_IMAGES = _config.get('genre_images', {})
DEFAULT_IMAGE = _config.get('default_image', 'default_ill.png')
GENRE_PRIORITY = _config.get('genre_priority', [])

COMMON_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: 'Noto Sans JP', 'Hiragino Sans', sans-serif;
  background: #FAF7F2;
  color: #2c2c2c;
  min-height: 100vh;
}
a { text-decoration: none; color: inherit; }

/* ナビ */
nav {
  background: #C0392B;
  padding: 0 1.5rem;
  display: flex;
  align-items: center;
  gap: 2rem;
  height: 56px;
  position: sticky;
  top: 0;
  z-index: 100;
  box-shadow: 0 2px 8px rgba(0,0,0,0.2);
}
nav .logo {
  color: #fff;
  font-size: 1.1rem;
  font-weight: 700;
  white-space: nowrap;
}
nav a {
  color: rgba(255,255,255,0.85);
  font-size: 0.9rem;
  padding: 0.25rem 0;
  border-bottom: 2px solid transparent;
  transition: color 0.2s, border-color 0.2s;
}
nav a:hover, nav a.active, nav a[aria-current="page"] {
  color: #fff;
  border-bottom-color: #fff;
}

/* ヘッダー */
.page-header {
  background: linear-gradient(135deg, #C0392B 0%, #8b1a10 100%);
  color: #fff;
  padding: 3rem 1.5rem 2.5rem;
  text-align: center;
}
.page-header h1 {
  font-size: clamp(1.6rem, 4vw, 2.4rem);
  font-weight: 700;
  letter-spacing: 0.05em;
  margin-bottom: 0.5rem;
}
.page-header p {
  font-size: 0.95rem;
  opacity: 0.85;
}

/* コンテナ */
.container {
  max-width: 1100px;
  margin: 0 auto;
  padding: 2rem 1.5rem;
}

/* セクション見出し */
.section-title {
  font-size: 1.25rem;
  font-weight: 700;
  color: #C0392B;
  border-left: 4px solid #C0392B;
  padding-left: 0.75rem;
  margin-bottom: 1.25rem;
}

/* カードグリッド */
.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 1.25rem;
  margin-bottom: 2.5rem;
}

/* 祭りカード */
.festival-card {
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
  transition: transform 0.2s, box-shadow 0.2s;
  display: flex;
  flex-direction: column;
  content-visibility: auto;
  contain-intrinsic-size: auto 480px;
}
.festival-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.13);
}
.card-img {
  width: 100%;
  height: 160px;
  object-fit: cover;
  background: #f0ebe3;
}
.card-body {
  padding: 1rem;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
}
.card-name {
  margin: 0;
  font-size: 1.05rem;
  font-weight: 700;
  color: #1a1a1a;
  line-height: 1.4;
}
.card-date {
  font-size: 0.85rem;
  color: #C0392B;
  font-weight: 600;
}
.card-location {
  font-size: 0.82rem;
  color: #666;
}
.card-time {
  font-size: 0.82rem;
  color: #666;
}
.card-rain {
  font-size: 0.78rem;
  color: #666;
}
.card-price {
  font-size: 0.78rem;
  color: #666;
}
.card-history {
  font-size: 0.78rem;
  color: #666;
}
.card-visitors {
  font-size: 0.78rem;
  color: #666;
}
.card-access {
  font-size: 0.78rem;
  color: #666;
}
.card-food {
  font-size: 0.78rem;
  color: #666;
}
.card-crowd {
  font-size: 0.78rem;
  color: #666;
}
.card-conflict {
  font-size: 0.78rem;
  color: #8a4b00;
}
.card-organizer {
  font-size: 0.78rem;
  color: #666;
}
.card-sources {
  font-size: 0.78rem;
  color: #666;
}
.card-alt {
  margin: -0.2rem 0 0;
  font-size: 0.78rem;
  color: #666;
}
.card-similar {
  margin: 0;
  font-size: 0.75rem;
  color: #666;
}
.card-badges {
  display: flex;
  gap: 0.4rem;
  flex-wrap: wrap;
  margin-top: 0.25rem;
}
.badge {
  display: inline-block;
  font-size: 0.72rem;
  padding: 0.18rem 0.5rem;
  border-radius: 20px;
  font-weight: 600;
}
.badge-genre {
  background: #f3e8e8;
  color: #C0392B;
}
.badge-trust-高 { background: #e8f5e9; color: #2e7d32; }
.badge-trust-中 { background: #fffde7; color: #f57f17; }
.badge-trust-低 { background: #ffebee; color: #c62828; }
.badge-check {
  background: #fff3e0;
  color: #e65100;
}
.badge-free {
  background: #e3f2fd;
  color: #1565c0;
}
.badge-heritage {
  background: #f3e5f5;
  color: #6a1b9a;
}
.card-official-link {
  display: inline-block;
  align-self: flex-start;
  margin-top: 0.15rem;
  font-size: 0.82rem;
  font-weight: 600;
  color: #C0392B;
  text-decoration: underline;
  text-underline-offset: 2px;
}
.card-official-link:hover {
  color: #8e2a1e;
}

/* パンくずリスト */
.breadcrumb {
  max-width: 1100px;
  margin: 0 auto;
  padding: 0.75rem 1.5rem 0;
}
.breadcrumb ol {
  display: flex;
  flex-wrap: wrap;
  list-style: none;
  padding: 0;
  margin: 0;
  font-size: 0.82rem;
  color: #777;
}
.breadcrumb li {
  display: flex;
  align-items: center;
}
.breadcrumb li:not(:last-child)::after {
  content: "›";
  margin: 0 0.5rem;
  color: #bbb;
}
.breadcrumb a {
  color: #777;
  text-decoration: underline;
  text-underline-offset: 2px;
}
.breadcrumb a:hover {
  color: #C0392B;
}
.breadcrumb li[aria-current="page"] {
  color: #444;
  font-weight: 600;
}

/* バッジリンク（都道府県・月） */
.badge-links {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-bottom: 2rem;
}
.badge-link {
  display: inline-block;
  background: #fff;
  border: 1.5px solid #ddd;
  border-radius: 6px;
  padding: 0.4rem 0.9rem;
  font-size: 0.9rem;
  color: #333;
  transition: background 0.15s, border-color 0.15s, color 0.15s;
}
.badge-link:hover {
  background: #C0392B;
  border-color: #C0392B;
  color: #fff;
}

/* フッター */
footer {
  text-align: center;
  padding: 2rem 1rem;
  font-size: 0.8rem;
  color: #999;
  border-top: 1px solid #e8e0d8;
  margin-top: 2rem;
}
/* 地の文中のリンク（フッター・404ページ等）：色だけに頼らずリンクと分かるよう下線を付ける */
footer a, .content-link a {
  text-decoration: underline;
  text-underline-offset: 2px;
}
footer a:hover, .content-link a:hover {
  text-decoration-thickness: 2px;
}

/* 地図ページ（地理配置グリッド） */
.geo-map-wrap {
  position: relative;
  width: 100%;
  overflow-x: auto;
  padding: 1rem 0 2rem;
}
.geo-map {
  position: relative;
  display: grid;
  grid-template-columns: repeat(13, minmax(54px, 1fr));
  grid-template-rows: repeat(12, 44px);
  gap: 5px;
  min-width: 720px;
  max-width: 900px;
  margin: 0 auto;
  background-repeat: no-repeat;
  background-position: center;
  background-size: 100% 100%;
  /* 背景に薄い日本列島シルエット（インラインSVG） */
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 130 120' preserveAspectRatio='none'%3E%3Cg fill='%23C0392B' fill-opacity='0.09'%3E%3Cellipse cx='116' cy='9' rx='9' ry='6'/%3E%3Cpath d='M96 20 Q106 28 105 44 Q102 58 92 64 L82 58 Q84 42 90 30 Z'/%3E%3Cpath d='M42 56 Q70 50 94 60 Q102 68 94 78 L58 80 Q46 72 40 64 Z'/%3E%3Cpath d='M16 76 Q30 72 38 80 L34 92 Q22 96 17 88 Z'/%3E%3Cellipse cx='11' cy='110' rx='6' ry='3'/%3E%3C/g%3E%3C/svg%3E");
}
.geo-pref {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 0.2rem;
  background: #fff;
  border: 1.5px solid #e0d8d0;
  border-radius: 6px;
  font-size: 0.78rem;
  line-height: 1.1;
  color: #555;
  transition: all 0.15s;
}
.geo-pref.has-data {
  background: #C0392B;
  border-color: #C0392B;
  color: #fff;
  font-weight: 600;
  box-shadow: 0 2px 6px rgba(192,57,43,0.3);
}
.geo-pref.has-data:hover {
  background: #8b1a10;
  transform: scale(1.08);
  z-index: 2;
}
.geo-pref.no-data {
  opacity: 0.5;
  pointer-events: none;
}
.map-legend {
  display: flex;
  gap: 1.5rem;
  justify-content: center;
  margin-top: 1rem;
  font-size: 0.85rem;
  color: #666;
}
.legend-item { display: flex; align-items: center; gap: 0.4rem; }
.legend-box {
  width: 16px; height: 16px; border-radius: 4px; display: inline-block;
}
.legend-box.has-data { background: #C0392B; }
.legend-box.no-data { background: #fff; border: 1.5px solid #e0d8d0; opacity: 0.5; }

/* カレンダーページ */
.month-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-bottom: 1.5rem;
}
.month-tab {
  padding: 0.5rem 1.2rem;
  background: #fff;
  border: 1.5px solid #ddd;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.15s;
}
.month-tab.active, .month-tab:hover {
  background: #C0392B;
  border-color: #C0392B;
  color: #fff;
}
.month-section { display: none; }
.month-section.active { display: block; }

/* スキップリンク（キーボード・スクリーンリーダー向け） */
.skip-link {
  position: absolute;
  left: -9999px;
  top: 0;
  background: #fff;
  color: #C0392B;
  padding: 0.75rem 1.25rem;
  z-index: 200;
  font-weight: 700;
  border-radius: 0 0 6px 0;
}
.skip-link:focus {
  left: 0;
}

a:focus-visible,
button:focus-visible,
[tabindex]:focus-visible {
  outline: 3px solid #C0392B;
  outline-offset: 2px;
  border-radius: 2px;
}

/* レスポンシブ */
@media (max-width: 600px) {
  .card-grid { grid-template-columns: 1fr; }
  nav { gap: 1rem; }
  .page-header { padding: 2rem 1rem 1.5rem; }
  .geo-map-wrap { overflow-x: hidden; display: flex; justify-content: center; }
  .geo-map {
    min-width: 720px;
    grid-template-columns: repeat(13, 54px);
    grid-template-rows: repeat(12, 44px);
    transform: scale(0.46);
    transform-origin: top center;
    margin-bottom: -1200px;
  }
  .geo-pref { font-size: 0.78rem; }
  .geo-map-wrap::after {
    content: "タップで各地域の祭りへ";
    display: block; text-align: center; font-size: 0.75rem;
    color: #999; margin-top: 0.5rem;
  }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.001ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.001ms !important;
    scroll-behavior: auto !important;
  }
  .festival-card:hover { transform: none; }
}

/* ダークモード（OS/ブラウザ側の配色設定を尊重） */
@media (prefers-color-scheme: dark) {
  body { background: #1b1815; color: #ECE6DC; }
  .festival-card { background: #2a2521; box-shadow: 0 2px 8px rgba(0,0,0,0.4); }
  .festival-card:hover { box-shadow: 0 8px 24px rgba(0,0,0,0.5); }
  .card-img { background: #3a332c; }
  .card-name { color: #F5F0E8; }
  .card-location { color: #b8b0a4; }
  .card-time { color: #b8b0a4; }
  .card-alt { color: #b8b0a4; }
  .card-rain { color: #b8b0a4; }
  .card-price { color: #b8b0a4; }
  .card-history { color: #b8b0a4; }
  .card-visitors { color: #b8b0a4; }
  .card-access { color: #b8b0a4; }
  .card-food { color: #b8b0a4; }
  .card-crowd { color: #b8b0a4; }
  .card-conflict { color: #e8b86a; }
  .card-organizer { color: #b8b0a4; }
  .card-sources { color: #b8b0a4; }
  .card-similar { color: #b8b0a4; }
  .badge-genre { background: #4a2e2a; color: #ff8a75; }
  .badge-trust-高 { background: #1e3a20; color: #7bc97e; }
  .badge-trust-中 { background: #3a3318; color: #f2c94c; }
  .badge-trust-低 { background: #3a1e1e; color: #ff8a80; }
  .badge-check { background: #3a2c14; color: #ffb74d; }
  .badge-free { background: #1a2a3a; color: #90caf9; }
  .badge-heritage { background: #2a1a33; color: #ce93d8; }
  .badge-link { background: #2a2521; border-color: #4a4238; color: #ECE6DC; }
  .badge-link:hover { color: #fff; }
  footer { color: #8a8378; border-top-color: #3a332c; }
  .breadcrumb ol { color: #a8a094; }
  .breadcrumb a { color: #a8a094; }
  .breadcrumb li[aria-current="page"] { color: #ECE6DC; }
  .month-tab { background: #2a2521; border-color: #4a4238; color: #ECE6DC; }
  .geo-pref { background: #2a2521; border-color: #4a4238; color: #b8b0a4; }
  .skip-link { background: #2a2521; color: #ff8a75; }
}

/* 印刷時：ナビ・スキップリンク・画像を省き、白地に黒文字でカードを途中で切らずに印刷する */
@media print {
  body { background: #fff !important; color: #000 !important; }
  nav, .skip-link { display: none !important; }
  .card-img { display: none !important; }
  .card-grid { display: block !important; }
  .festival-card {
    background: #fff !important; color: #000 !important;
    box-shadow: none !important; border: 1px solid #999;
    margin-bottom: 0.6rem; break-inside: avoid; page-break-inside: avoid;
    content-visibility: visible !important;
  }
  .festival-card:hover { transform: none !important; }
  .card-name, .card-location, .card-time, .card-alt, .card-rain, .card-price,
  .card-history, .card-visitors, .card-access, .card-food, .card-crowd,
  .card-conflict, .card-organizer, .card-sources, .card-similar { color: #000 !important; }
}
"""

NAV_HTML = """<nav aria-label="メインナビゲーション">
  <span class="logo"><span aria-hidden="true">🎉</span> 全国祭り情報</span>
  <a href="../index.html">ホーム</a>
  <a href="../map.html">地図</a>
  <a href="../calendar.html">カレンダー</a>
</nav>"""

NAV_ROOT_HTML = """<nav aria-label="メインナビゲーション">
  <span class="logo"><span aria-hidden="true">🎉</span> 全国祭り情報</span>
  <a href="index.html">ホーム</a>
  <a href="map.html">地図</a>
  <a href="calendar.html">カレンダー</a>
</nav>"""

ALL_PREFS = [
    "北海道","青森県","岩手県","宮城県","秋田県","山形県","福島県",
    "茨城県","栃木県","群馬県","埼玉県","千葉県","東京都","神奈川県",
    "新潟県","富山県","石川県","福井県","山梨県","長野県","岐阜県",
    "静岡県","愛知県","三重県","滋賀県","京都府","大阪府","兵庫県",
    "奈良県","和歌山県","鳥取県","島根県","岡山県","広島県","山口県",
    "徳島県","香川県","愛媛県","高知県","福岡県","佐賀県","長崎県",
    "熊本県","大分県","宮崎県","鹿児島県","沖縄県"
]

MONTH_NAMES = {
    1:"1月",2:"2月",3:"3月",4:"4月",5:"5月",6:"6月",
    7:"7月",8:"8月",9:"9月",10:"10月",11:"11月",12:"12月"
}


def load_data():
    if os.path.exists(FESTIVALS_JSON):
        with open(FESTIVALS_JSON, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"last_updated": "", "festivals": []}


def get_image_url(festival):
    filename = select_image_filename(festival)
    return f"{IMAGE_BASE_URL}/{filename}"


def select_image_filename(festival):
    """ジャンルから画像ファイル名を決定する。
    genre_priority 順で最初にマッチしたジャンルの画像を使う。
    優先リストに無いジャンルは祭りのgenre出現順で次点評価。
    どれもマッチしなければ default_image。
    """
    genres = festival.get('genre') or []
    # 1. genre_priority順で、この祭りが持つジャンルを探す
    for p in GENRE_PRIORITY:
        if p in genres and p in GENRE_IMAGES:
            return GENRE_IMAGES[p]
    # 2. 優先リストに無いが画像があるジャンルを、祭りのgenre順で探す
    for g in genres:
        if g in GENRE_IMAGES:
            return GENRE_IMAGES[g]
    # 3. フォールバック
    return DEFAULT_IMAGE


def format_date(date_str):
    if not date_str:
        return "日程未定"
    # 日程が未発表・未確認で「不明」と記録された祭りは、空の場合と同じく「日程未定」と表示する
    # （カードに「📅 不明」とだけ出ると情報の欠落に見えるため。中止・延期などの表記はそのまま）
    if isinstance(date_str, str) and date_str.strip() == '不明':
        return "日程未定"
    try:
        d = datetime.strptime(date_str, '%Y-%m-%d')
        return f"{d.month}月{d.day}日"
    except:
        return date_str


def date_time_html(date_str, with_year=False):
    """表示用の日付文字列を返す。YYYY-MM-DD 形式なら <time datetime> で囲む（それ以外はエスケープのみ）。
    with_year=True のときは「2026年12月1日」のように年も表示する。"""
    label = esc(format_date(date_str))
    if isinstance(date_str, str):
        try:
            d = datetime.strptime(date_str, '%Y-%m-%d')
            if with_year:
                label = esc(f"{d.year}年{d.month}月{d.day}日")
            return f'<time datetime="{date_str}">{label}</time>'
        except ValueError:
            pass
    return label


def _spans_years(date_start, date_end):
    """開始日と終了日がともに YYYY-MM-DD 形式で、年をまたぐ場合に True を返す。"""
    try:
        return datetime.strptime(date_start, '%Y-%m-%d').year != datetime.strptime(date_end, '%Y-%m-%d').year
    except (TypeError, ValueError):
        return False


HERITAGE_PREFIX = '国指定重要無形民俗文化財'
# scale は国指定で始まるが、指定対象が祭りの中で奉納される芸能・別行事であり、
# 祭り（催し）そのものの指定とは言い切れないもの（鷲宮催馬楽神楽→夏越祭、男鹿のナマハゲ→柴灯まつり、黒川能→王祇祭）
HERITAGE_EXCLUDE_IDS = {'festival_144', 'festival_168', 'festival_1131'}
# 括弧書きの補足が「指定年・ユネスコ登録・三大〇〇」等の注記である場合だけ、祭り自体の指定とみなす
_HERITAGE_NOTE_RE = re.compile(r'^(?:[0-9０-９]{4}年|昭和|平成|令和|ユネスコ|日本三|第1回)')


def is_national_heritage(f):
    """scale が「国指定重要無形民俗文化財」で始まり、祭りそのものが指定を受けていると読める場合のみ True。
    - 「〇〇は国指定…」「〜を奉奏（国指定…）」など、祭りの一部・別の芸能の指定は先頭一致しないので除外
    - 直後の括弧が「（〇〇神楽）」「（〇〇行事）」など別名称の補足なら、指定対象が祭りの一部の可能性があるため除外
    - 特別公演など、伝統行事そのものではない催しは除外
    """
    scale = f.get('scale')
    if not isinstance(scale, str):
        return False
    s = scale.strip()
    if not s.startswith(HERITAGE_PREFIX):
        return False
    if f.get('id') in HERITAGE_EXCLUDE_IDS or '公演' in (f.get('name') or ''):
        return False
    rest = s[len(HERITAGE_PREFIX):]
    if rest.startswith(('（', '(')):
        return bool(_HERITAGE_NOTE_RE.match(rest[1:].strip()))
    return True


def festival_card_html(f, img_path_prefix="", index=None):
    trust = f.get('trust_level', '低')
    trust_color = TRUST_COLORS.get(trust, '#999')
    check_badge = '<span class="badge badge-check"><span aria-hidden="true">⚠️</span> 要確認</span>' if f.get('requires_check') else ''
    genres = f.get('genre') or []
    # ジャンル名もデータ由来の文字列のため、祭り名・所在地と同様に HTML エスケープしてから表示する
    genre_badges = ''.join(f'<span class="badge badge-genre">{esc(g)}</span>' for g in genres[:2])
    # 入場・観覧無料と判明している祭り（is_free が true）のみ「無料」バッジを表示する（不明・有料は表示しない）
    free_badge = '<span class="badge badge-free">無料</span>' if f.get('is_free') is True else ''
    # 祭りそのものが国指定重要無形民俗文化財と判断できる場合のみ指定バッジを表示する（判定は is_national_heritage）
    heritage_badge = f'<span class="badge badge-heritage">{HERITAGE_PREFIX}</span>' if is_national_heritage(f) else ''
    date_end = f.get('date_end', '')
    # 有効な日付（YYYY-MM-DD）は <time datetime> で囲み機械可読にする（表示文字列は従来どおり）
    date_start = f.get('date_start', '')
    # 年をまたぐ開催期間（例: 12月1日〜1月17日）は月日だけだとどの年か分かりにくいため、両端に年を付ける
    with_year = bool(date_end) and _spans_years(date_start, date_end)
    date_label = date_time_html(date_start, with_year=with_year)
    if date_end and date_end != date_start:
        date_label += f" 〜 {date_time_html(date_end, with_year=with_year)}"
    # 開始時刻が妥当な HH:MM の場合のみ、日付の下に時刻を表示する（「不明」「頃」等は表示しない）
    # 終了時刻も妥当なら「17:30〜20:00」、無ければ「17:30〜」とする
    time_html = ''
    t_start = _jsonld_time(f.get('time_start'))
    if t_start:
        t_end = _jsonld_time(f.get('time_end'))
        t_label = f'<time datetime="{t_start}">{t_start}</time>〜'
        if t_end:
            t_label += f'<time datetime="{t_end}">{t_end}</time>'
        time_html = f'<div class="card-time"><span aria-hidden="true">🕒</span> {t_label}</div>'
    pref = f.get('prefecture', '')
    city = f.get('city', '')
    # 市区町村が「不明」のみ（補足なし）の場合は「〇〇県 不明」と見えないよう都道府県だけを表示する
    # （補足付きの「不明（…）」は情報として残す）
    if isinstance(city, str) and city.strip() == '不明':
        city = ''
    location = f"{pref} {city}".strip()
    # 主催団体（organizer）が判明している場合のみ、所在地の下に小さく表示する
    # （空・「不明」で始まるものは推測せず表示しない。長文は60文字で省略）
    organizer = f.get('organizer')
    organizer_html = ''
    if isinstance(organizer, str):
        o_text = ' '.join(organizer.split())
        if o_text and not o_text.startswith('不明'):
            if len(o_text) > 60:
                o_text = o_text[:60] + '…'
            organizer_html = f'<div class="card-organizer"><span aria-hidden="true">🏮</span> 主催：{esc(o_text)}</div>'
    # 雨天時の対応（雨天決行・荒天中止・順延など）が判明している場合のみ、所在地の下に小さく表示する
    # （空・「不明」で始まるものは推測せず表示しない。長文は80文字で省略）
    rain = f.get('rain_policy')
    rain_html = ''
    if isinstance(rain, str) and rain.strip() and not rain.strip().startswith('不明'):
        rain_text = rain.strip()
        if len(rain_text) > 80:
            rain_text = rain_text[:80] + '…'
        rain_html = f'<div class="card-rain"><span aria-hidden="true">☔</span> 雨天時：{esc(rain_text)}</div>'
    # 有料と判明している祭り（is_free が false）で料金情報がある場合のみ、雨天時の下に小さく表示する
    # （空・「不明」で始まるものは推測せず表示しない。長文は80文字で省略）
    price = f.get('price')
    price_html = ''
    if f.get('is_free') is False and isinstance(price, str) and price.strip() and not price.strip().startswith('不明'):
        price_text = price.strip()
        if len(price_text) > 80:
            price_text = price_text[:80] + '…'
        price_html = f'<div class="card-price"><span aria-hidden="true">💴</span> 料金：{esc(price_text)}</div>'
    # 歴史年数（history_years）が1以上の整数で判明している場合のみ、料金の下に「歴史：約N年」と小さく表示する
    # （0・空・不明・数値以外は推測せず表示しない。伝承に基づく年数も含むため「約」を付ける）
    hist = f.get('history_years')
    history_html = ''
    if isinstance(hist, int) and not isinstance(hist, bool) and hist >= 1:
        history_html = f'<div class="card-history"><span aria-hidden="true">📜</span> 歴史：約{hist:,}年</div>'
    # 来場者数・参加者数（visitors）が判明している場合のみ、歴史の下に「人出・規模：…」と小さく表示する
    # （空・「不明」で始まるもの、人数を表す「人」「名」を含まない値は推測せず表示しない。長文は60文字で省略）
    visitors = f.get('visitors')
    visitors_html = ''
    if isinstance(visitors, str):
        v_text = visitors.strip()
        if v_text and not v_text.startswith('不明') and ('人' in v_text or '名' in v_text):
            if len(v_text) > 60:
                v_text = v_text[:60] + '…'
            visitors_html = f'<div class="card-visitors"><span aria-hidden="true">👥</span> 人出・規模：{esc(v_text)}</div>'
    # アクセス（会場への行き方）が判明している場合は、人出の下に小さく表示する（長文は省略）
    access = f.get('access')
    access_html = ''
    if isinstance(access, str):
        a_text = access.strip()
        if a_text and not a_text.startswith('不明'):
            if len(a_text) > 60:
                a_text = a_text[:60] + '…'
            access_html = f'<div class="card-access"><span aria-hidden="true">🚃</span> アクセス：{esc(a_text)}</div>'
    # 屋台・出店の情報（food_stalls）が判明している場合のみ、アクセスの下に小さく表示する
    # （空・「不明」で始まるものは推測せず表示しない。「露店なし」等もそのまま情報として表示。長文は60文字で省略）
    food = f.get('food_stalls')
    food_html = ''
    if isinstance(food, str):
        fs_text = food.strip()
        if fs_text and not fs_text.startswith('不明'):
            if len(fs_text) > 60:
                fs_text = fs_text[:60] + '…'
            food_html = f'<div class="card-food"><span aria-hidden="true">🍢</span> 屋台・出店：{esc(fs_text)}</div>'
    # 混雑度（crowd_level）が判明している場合のみ、屋台の下に小さく表示する
    # （空・「不明」で始まるものは推測せず表示しない。長文は60文字で省略）
    crowd = f.get('crowd_level')
    crowd_html = ''
    if isinstance(crowd, str):
        c_text = crowd.strip()
        if c_text and not c_text.startswith('不明'):
            if len(c_text) > 60:
                c_text = c_text[:60] + '…'
            crowd_html = f'<div class="card-crowd"><span aria-hidden="true">🚶</span> 混雑：{esc(c_text)}</div>'
    # ソース間で情報が矛盾している場合（conflict_note が「⚠️ 矛盾：」「⚠️ 矛盾:」で始まるもののみ）、混雑の下に注記する
    # （「矛盾は解消」等の解消済みメモや内部向けメモは表示しない。長文は60文字で省略）
    conflict = f.get('conflict_note')
    conflict_html = ''
    if isinstance(conflict, str):
        m = re.match(r'^\s*⚠\ufe0f?\s*矛盾\s*[：:]\s*(.+)$', conflict, re.S)
        if m:
            cf_text = ' '.join(m.group(1).split())
            if len(cf_text) > 60:
                cf_text = cf_text[:60] + '…'
            conflict_html = f'<div class="card-conflict"><span aria-hidden="true">⚠️</span> 矛盾：{esc(cf_text)}</div>'
    # 信頼度の根拠として、確認した情報源（http(s)のURLがあるもの・URL重複除外）の件数を表示する
    src_urls = set()
    src_official = set()
    for src in (f.get('sources') or []):
        if isinstance(src, dict):
            u = src.get('url')
            if isinstance(u, str) and u.strip().startswith(('http://', 'https://')):
                u = u.strip()
                src_urls.add(u)
                if src.get('is_official') is True:
                    src_official.add(u)
    sources_html = ''
    if src_urls:
        official_part = f'（うち公式{len(src_official)}件）' if src_official else ''
        sources_html = f'<div class="card-sources"><span aria-hidden="true">🔎</span> 情報源：{len(src_urls)}件{official_part}</div>'
    img_url = get_image_url(f)
    img_attrs = 'loading="eager" fetchpriority="high" decoding="async"' if index == 0 else 'loading="lazy" decoding="async"'
    # カード画像は祭り本体の写真ではなくジャンル別の共通イラストのため、直後の見出し（祭り名）の重複読み上げを避け、
    # 実際の内容（どのジャンルのイラストか）を代替テキストにする
    img_file = select_image_filename(f)
    alt_genre = next(
        (g for g in list(GENRE_PRIORITY) + list(genres) if g in genres and GENRE_IMAGES.get(g) == img_file),
        '祭り',
    )
    img_alt = f"{alt_genre}のイメージイラスト"
    official_url = f.get('official_url', '')
    official_link = ''
    if official_url and official_url != '不明' and official_url.startswith(('http://', 'https://')):
        official_link = (
            f'<a class="card-official-link" href="{esc(official_url)}" target="_blank" '
            f'rel="noopener noreferrer" aria-label="{esc(f.get("name",""))}の公式サイト（新しいタブで開きます）">'
            f'<span aria-hidden="true">🔗</span> 公式サイト</a>'
        )
    # 別表記（空・「不明」・正式名称と同じものは除き、重複除外で最大3件）を祭り名の下に小さく表示する
    alt_seen = []
    for a in (f.get('alternate_names') or []):
        if isinstance(a, str):
            a = a.strip()
            if a and a != '不明' and a != f.get('name', '') and a not in alt_seen:
                alt_seen.append(a)
    alt_html = f'<p class="card-alt">別表記：{esc("・".join(alt_seen[:3]))}</p>' if alt_seen else ''
    # 名称が似ているだけで別の祭りの可能性がある場合（similar_name_warning が true）は小さく注記する
    similar_html = (
        '<p class="card-similar">※名称が似た別の祭りがある可能性があります</p>'
        if f.get('similar_name_warning') is True else ''
    )
    # 各カードは単独で完結した祭り情報のため、意味的な区切りとして <article> で囲む（見た目はクラスのCSSで従来どおり）
    return f"""<article class="festival-card">
  <img class="card-img" src="{img_url}" alt="{esc(img_alt)}" width="928" height="1152" {img_attrs}>
  <div class="card-body">
    <h3 class="card-name">{esc(f.get('name',''))}</h3>
    {alt_html}
    {similar_html}
    <div class="card-date"><span aria-hidden="true">📅</span> {date_label}</div>
    {time_html}
    <div class="card-location"><span aria-hidden="true">📍</span> {esc(location)}</div>
    {organizer_html}
    {rain_html}
    {price_html}
    {history_html}
    {visitors_html}
    {access_html}
    {food_html}
    {crowd_html}
    {conflict_html}
    {sources_html}
    <div class="card-badges">
      {genre_badges}
      {free_badge}{heritage_badge}
      <span class="badge badge-trust-{trust}" style="background:{TRUST_COLORS.get(trust,'#eee')}1a;color:{trust_color};">[信頼度:{trust}]</span>
      {check_badge}
    </div>
    {official_link}
  </div>
</article>"""


def _jsonld_time(value):
    """'HH:MM' 形式の妥当な時刻ならそのまま返し、それ以外（不明・頃・日没等）は None を返す。"""
    if not isinstance(value, str) or not re.fullmatch(r'\d{2}:\d{2}', value):
        return None
    try:
        datetime.strptime(value, '%H:%M')
    except ValueError:
        return None
    return value


def event_jsonld(festivals):
    """祭りリストから schema.org Event の構造化データ（JSON-LD）を生成する。
    startDateが無い/不正な祭りは対象外（Eventの必須項目のため）。
    """
    events = []
    for f in festivals:
        date_start = f.get('date_start', '')
        try:
            datetime.strptime(date_start, '%Y-%m-%d')
        except (ValueError, TypeError):
            continue
        pref = f.get('prefecture', '')
        city = f.get('city', '')
        city = city.strip() if isinstance(city, str) else ''
        # 市区町村が「不明」等の場合は所在地名・addressLocality に含めない（推測しない）
        if city.startswith('不明'):
            city = ''
        event = {
            "@type": "Event",
            "name": f.get('name', ''),
            "startDate": date_start,
        }
        # 同じ祭りがトップ・都道府県・月別の複数ページに載るため、祭りIDから安定した @id を付け同一Eventと示す
        fest_id = f.get('id', '')
        if isinstance(fest_id, str) and re.fullmatch(r'[A-Za-z0-9_-]+', fest_id.strip()):
            event["@id"] = f"{SITE_BASE_URL}/#event-{fest_id.strip()}"
        event.update({
            # 名称に【…中止…】と明記された祭りは中止扱い、それ以外は予定どおり
            "eventStatus": (
                "https://schema.org/EventCancelled"
                if re.search(r'【[^】]*中止[^】]*】', f.get('name', '') or '')
                else "https://schema.org/EventScheduled"
            ),
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
            # 掲載情報（名称・説明文）は日本語であることを明示する
            "inLanguage": "ja",
            "location": {
                "@type": "Place",
                "name": f"{pref}{city}".strip(),
                "address": {
                    "@type": "PostalAddress",
                    "addressRegion": pref,
                    **({"addressLocality": city} if city else {}),
                    "addressCountry": "JP",
                },
            },
        })
        start_time = _jsonld_time(f.get('time_start'))
        if start_time:
            event["startDate"] = f"{date_start}T{start_time}:00+09:00"
        date_end = f.get('date_end', '')
        if date_end and date_end != '不明':
            try:
                datetime.strptime(date_end, '%Y-%m-%d')
                event["endDate"] = date_end
                end_time = _jsonld_time(f.get('time_end'))
                if start_time and end_time:
                    end_dt = f"{date_end}T{end_time}:00+09:00"
                    # 終了が開始より前になる（日付またぎ等）場合は時刻を付けない
                    if end_dt >= event["startDate"]:
                        event["endDate"] = end_dt
            except ValueError:
                pass
        alt_names = [
            a.strip() for a in (f.get('alternate_names') or [])
            if isinstance(a, str) and a.strip() and a.strip() != '不明'
            and a.strip() != f.get('name', '')
        ]
        if alt_names:
            event["alternateName"] = alt_names if len(alt_names) > 1 else alt_names[0]
        history_desc = f.get('history_description', '')
        if history_desc and history_desc != '不明':
            event["description"] = history_desc
        else:
            # 由来が不明な祭りも、既知の項目（所在地・ジャンル）だけで説明文を組み立てる（推測は加えない）
            genres = [g for g in (f.get('genre') or []) if isinstance(g, str) and g.strip() and g != '不明']
            place = f"{pref}{city}".strip()
            if place:
                genre_part = f"（{'・'.join(genres)}）" if genres else ""
                event["description"] = f"{place}で開催される「{f.get('name', '')}」{genre_part}の開催情報。"
        # ジャンル（花火・神輿など、空・「不明」は除く）を keywords として示す
        kw = []
        for g in (f.get('genre') or []):
            if isinstance(g, str) and g.strip() and g.strip() != '不明' and g.strip() not in kw:
                kw.append(g.strip())
        if kw:
            event["keywords"] = ",".join(kw)
        # 公式サイトは http(s) 始まりの有効なURLのみ url として出力する（「不明（公式URL未確認）」等の文字列は除外）
        official_url = f.get('official_url', '')
        official_url = official_url.strip() if isinstance(official_url, str) else ''
        if not official_url.startswith(('http://', 'https://')):
            official_url = ''
        if official_url:
            event["url"] = official_url
        # 公式SNSアカウント（http(s)始まりの有効なURLのみ）を sameAs として関連付ける
        sns = f.get('sns_accounts') or {}
        same_as = []
        if isinstance(sns, dict):
            for v in sns.values():
                if isinstance(v, str) and v.strip().startswith(('http://', 'https://')) and v.strip() not in same_as:
                    same_as.append(v.strip())
        if same_as:
            event["sameAs"] = same_as if len(same_as) > 1 else same_as[0]
        organizer = f.get('organizer', '')
        organizer = organizer.strip() if isinstance(organizer, str) else ''
        # 「不明（要確認）」など「不明」で始まる説明文は主催者名ではないため organizer として出力しない
        if organizer and not organizer.startswith('不明'):
            event["organizer"] = {"@type": "Organization", "name": organizer}
            # 主催者の連絡先として、有効な公式サイトURLがあれば organizer.url にも示す（Google推奨プロパティ）
            if official_url:
                event["organizer"]["url"] = official_url
        event["image"] = get_image_url(f)
        if f.get('is_free') is True:
            # 入場無料であることを Event 自体にも明示する（is_free が true の場合のみ。不明時は付けない）
            event["isAccessibleForFree"] = True
            offer = {
                "@type": "Offer",
                "price": "0",
                "priceCurrency": "JPY",
                "availability": "https://schema.org/InStock",
            }
            if official_url:
                offer["url"] = official_url
            event["offers"] = offer
        else:
            if f.get('is_free') is False:
                # 有料と判明している祭り（is_free が false の場合のみ。不明時は付けない）は無料でないことを明示する
                event["isAccessibleForFree"] = False
            # 有料の祭りは、チケット販売ページ（http(s)始まりの有効なURL）があれば Offer として示す
            # （金額は推測しないため price は付けない）
            ticket_url = f.get('ticket_url', '')
            if isinstance(ticket_url, str) and ticket_url.strip().startswith(('http://', 'https://')):
                event["offers"] = {"@type": "Offer", "url": ticket_url.strip()}
        events.append(event)
    if not events:
        return ""
    payload = {"@context": "https://schema.org", "@graph": events}
    json_str = json.dumps(payload, ensure_ascii=False).replace('</', '<\\/')
    return f'<script type="application/ld+json">{json_str}</script>'


def breadcrumb_jsonld(items):
    """(name, url) のリストから schema.org BreadcrumbList の構造化データ（JSON-LD）を生成する。
    検索結果にパンくずリストを表示させ、ページの階層関係を伝える。
    """
    if not items:
        return ""
    payload = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": i + 1,
                "name": name,
                "item": url,
            }
            for i, (name, url) in enumerate(items)
        ],
    }
    json_str = json.dumps(payload, ensure_ascii=False).replace('</', '<\\/')
    return f'<script type="application/ld+json">{json_str}</script>'


def breadcrumb_html(items):
    """(name, url) のリストから、画面に表示するパンくずリストのHTMLを生成する。
    breadcrumb_jsonld() と同じitemsを渡すことで、構造化データと表示内容を一致させる。
    最後の項目は現在地としてリンクなし・aria-current="page"で表示する。
    """
    if not items:
        return ""
    parts = []
    last_index = len(items) - 1
    for i, (name, url) in enumerate(items):
        if i == last_index:
            parts.append(f'<li aria-current="page">{esc(name)}</li>')
        else:
            parts.append(f'<li><a href="{esc(url)}">{esc(name)}</a></li>')
    return f'<nav class="breadcrumb" aria-label="パンくずリスト"><ol>{"".join(parts)}</ol></nav>'


def website_jsonld():
    """トップページ用 schema.org WebSite / Organization の構造化データ（JSON-LD）を生成する。
    検索エンジンにサイト全体の名称・運営主体を明示し、検索結果でのサイト名表示等を助ける。
    """
    payload = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "name": "全国祭り情報",
                "url": f"{SITE_BASE_URL}/",
                "inLanguage": "ja",
            },
            {
                "@type": "Organization",
                "name": "全国祭り情報",
                "url": f"{SITE_BASE_URL}/",
                "logo": f"{IMAGE_BASE_URL.rstrip('/')}/{DEFAULT_IMAGE}",
            },
        ],
    }
    json_str = json.dumps(payload, ensure_ascii=False).replace('</', '<\\/')
    return f'<script type="application/ld+json">{json_str}</script>'


def html_page(title, body, nav=NAV_ROOT_HTML, extra_head="", description="全国の祭り・花火大会情報をまとめてチェック。開催日程・場所・料金・アクセスなど最新情報を随時更新中。", url_path="", footer="", og_image_filename=None, geo_region=None, geo_placename=None):
    description = esc(description.replace('\n', ' '))
    full_title = esc(title if title.endswith("全国祭り情報") else f"{title} | 全国祭り情報")
    canonical_url = f"{SITE_BASE_URL}/{quote(url_path)}" if url_path else f"{SITE_BASE_URL}/"
    current_nav_href = {'': 'index.html', 'map.html': 'map.html', 'calendar.html': 'calendar.html'}.get(url_path)
    if current_nav_href:
        nav = nav.replace(f'href="{current_nav_href}"', f'href="{current_nav_href}" aria-current="page"')
    # ページに関連する祭りのジャンル画像があれば使い、無ければ全ページ共通の既定画像にフォールバックする。
    # 画像アセットは全て同一サイズ・同一形式（928x1152, JPEG）のため、og:image:width/height/typeは変更不要。
    og_image = f"{IMAGE_BASE_URL.rstrip('/')}/{og_image_filename or DEFAULT_IMAGE}"
    geo_meta = (
        f'  <meta name="geo.region" content="{esc(geo_region)}">\n  <meta name="geo.placename" content="{esc(geo_placename)}">\n'
        if geo_region else ''
    )
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#C0392B" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#1b1815" media="(prefers-color-scheme: dark)">
  <meta name="color-scheme" content="light dark">
  <meta name="msapplication-TileColor" content="#C0392B">
  <meta name="format-detection" content="telephone=no">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <meta name="application-name" content="全国祭り情報">
  <meta name="apple-mobile-web-app-title" content="全国祭り情報">
  <meta name="mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-status-bar-style" content="default">
  <meta name="author" content="全国祭り情報">
  <meta name="rating" content="general">
{geo_meta}  <meta name="description" content="{description}">
  <link rel="canonical" href="{canonical_url}">
  <link rel="alternate" hreflang="ja" href="{canonical_url}">
  <link rel="alternate" hreflang="x-default" href="{canonical_url}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <meta name="googlebot" content="index, follow, max-snippet:-1, max-image-preview:large">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="全国祭り情報">
  <meta property="og:locale" content="ja_JP">
  <meta property="og:title" content="{full_title}">
  <meta property="og:description" content="{description}">
  <meta property="og:url" content="{canonical_url}">
  <meta property="og:image" content="{og_image}">
  <meta property="og:image:secure_url" content="{og_image}">
  <meta property="og:image:type" content="image/jpeg">
  <meta property="og:image:width" content="928">
  <meta property="og:image:height" content="1152">
  <meta property="og:image:alt" content="全国の祭り・花火大会情報を紹介するイラスト">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{full_title}">
  <meta name="twitter:description" content="{description}">
  <meta name="twitter:image" content="{og_image}">
  <meta name="twitter:image:alt" content="全国の祭り・花火大会情報を紹介するイラスト">
  <link rel="dns-prefetch" href="//www.googletagmanager.com">
  <link rel="preconnect" href="https://www.googletagmanager.com">
  <link rel="preconnect" href="https://www.google-analytics.com">
  <!-- Google tag (gtag.js) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-6NXKRMQDZ0"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
    gtag('config', 'G-6NXKRMQDZ0');
  </script>
  <title>{full_title}</title>
  <link rel="icon" href="{FAVICON_HREF}">
  <link rel="manifest" href="{SITE_BASE_URL}/manifest.json">
  <link rel="sitemap" type="application/xml" title="Sitemap" href="{SITE_BASE_URL}/sitemap.xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;600;700&display=swap" rel="stylesheet">
  <style>{COMMON_CSS}</style>
  {extra_head}
</head>
<body>
<a href="#main" class="skip-link">メインコンテンツへスキップ</a>
<header>
{nav}
</header>
<main id="main">
{body}
</main>
{footer}
</body>
</html>"""


def generate_index(festivals, last_updated):
    """ホームページ：祭りカード一覧"""
    sorted_festivals = sorted(
        festivals,
        key=lambda f: f.get('date_start') or '9999'
    )
    cards = ''.join(festival_card_html(f, index=i) for i, f in enumerate(sorted_festivals))
    pref_links = ''.join(
        f'<a class="badge-link" href="prefecture/{p}.html">{p}</a>'
        for p in sorted(set(f.get('prefecture','') for f in festivals if f.get('prefecture')))
    )
    body = f"""<div class="page-header">
  <h1><span aria-hidden="true">🎉</span> 全国祭り情報</h1>
  <p>全国の祭りをまとめてチェック。随時更新中。</p>
</div>
<div class="container">
  <h2 class="section-title">開催が近い順</h2>
  <div class="card-grid">{cards}</div>
  <h2 class="section-title">都道府県から探す</h2>
  <div class="badge-links">{pref_links}</div>
</div>"""
    footer_html = f'<footer>最終更新: {last_updated} &nbsp;|&nbsp; <a href="map.html">地図から探す</a> &nbsp;|&nbsp; <a href="calendar.html">カレンダーで見る</a></footer>'
    today_str = datetime.now().strftime('%Y-%m-%d')
    upcoming_festivals = [
        f for f in sorted_festivals
        if f.get('date_start') and f.get('date_start') >= today_str
    ][:30]

    os.makedirs(DOCS_DIR, exist_ok=True)
    with open(os.path.join(DOCS_DIR, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(html_page(
            "全国祭り情報", body,
            extra_head=website_jsonld() + event_jsonld(upcoming_festivals),
            description="全国の祭り・花火大会情報をまとめてチェック。開催日程・場所・料金・アクセスなど最新情報を随時更新中。",
            url_path="", footer=footer_html,
        ))
    print("docs/index.html を生成しました")


def generate_map(festivals, last_updated):
    """地図ページ：配布素材ベースの精密な日本地図。祭り有無で朱/グレー色分け。"""
    has_data = set(f.get('prefecture','') for f in festivals)

    PREF_TO_ID = {'北海道': 'hokkaido', '青森県': 'aomori', '秋田県': 'akita', '岩手県': 'iwate', '山形県': 'yamagata', '宮城県': 'miyagi', '福島県': 'fukushima', '群馬県': 'gunma', '栃木県': 'tochigi', '茨城県': 'ibaraki', '埼玉県': 'saitama', '千葉県': 'chiba', '東京都': 'tokyo', '神奈川県': 'kanagawa', '新潟県': 'nigata', '富山県': 'toyama', '石川県': 'ishikawa', '福井県': 'fukui', '長野県': 'nagano', '岐阜県': 'gifu', '山梨県': 'yamanashi', '愛知県': 'aichi', '静岡県': 'shizuoka', '京都府': 'kyoto', '滋賀県': 'shiga', '大阪府': 'osaka', '奈良県': 'nara', '三重県': 'mie', '和歌山県': 'wakayama', '兵庫県': 'hyougo', '鳥取県': 'tottori', '岡山県': 'okayama', '島根県': 'shimane', '広島県': 'hiroshima', '山口県': 'yamaguchi', '香川県': 'kagawa', '愛媛県': 'ehime', '徳島県': 'tokushima', '高知県': 'kouchi', '福岡県': 'fukuoka', '佐賀県': 'saga', '長崎県': 'nagasaki', '大分県': 'oita', '熊本県': 'kumamoto', '宮崎県': 'miyazaki', '鹿児島県': 'kagoshima', '沖縄県': 'okinawa'}

    REGIONS = [('hokkaido-touhoku', '北海道・東北', ['北海道', '青森県', '秋田県', '岩手県', '山形県', '宮城県', '福島県']), ('kantou', '関東', ['群馬県', '栃木県', '茨城県', '埼玉県', '千葉県', '東京都', '神奈川県']), ('tyubu', '中部', ['新潟県', '富山県', '石川県', '福井県', '長野県', '岐阜県', '山梨県', '愛知県', '静岡県']), ('kinki', '近畿', ['京都府', '滋賀県', '大阪府', '奈良県', '三重県', '和歌山県', '兵庫県']), ('tyugoku', '中国', ['鳥取県', '岡山県', '島根県', '広島県', '山口県']), ('shikoku', '四国', ['香川県', '愛媛県', '徳島県', '高知県']), ('kyusyu', '九州・沖縄', ['福岡県', '佐賀県', '長崎県', '大分県', '熊本県', '宮崎県', '鹿児島県', '沖縄県'])]

    def short(p):
        for suf in ("県", "府", "都"):
            if p.endswith(suf):
                return p[:-1]
        return p

    region_html = ''
    for region_id, region_label, prefs in REGIONS:
        cells = ''
        for pref in prefs:
            pid = PREF_TO_ID[pref]
            label = short(pref)
            if pref in has_data:
                cells += (
                    f'<a href="prefecture/{pref}.html">'
                    f'<div id="{pid}" class="has-data"><p>{label}</p></div></a>'
                )
            else:
                cells += (
                    f'<span class="cell-wrap">'
                    f'<div id="{pid}" class="no-data"><p>{label}</p></div></span>'
                )
        region_html += (
            f'<div id="{region_id}" class="clearfix">'
            f'<p class="area-title">{region_label}</p>'
            f'<div class="area">{cells}</div></div>'
        )

    data_count = len([p for p in PREF_TO_ID if p in has_data])

    map_css = """<style>
/* CSS Document */




.clearfix:after {
  content: ".";
  display: block;
  clear: both;
  height: 0;
  visibility: hidden;
}

/******* 地図成形 *******/
#japan-map div div.area div {
    border: 1px #ffffff solid;
    text-align: center;
    font-size: 14px;
     display: flex;
        display: -webkit-flex;
     align-items: center; /* 縦方向中央揃え */
         -webkit-align-items: center; /* 縦方向中央揃え（Safari用） */
     justify-content: center; /* 横方向中央揃え */
         -webkit-justify-content: center; /* 横方向中央揃え（Safari用） */
    border-radius: 6px;
        -webkit-border-radius: 6px;
    position: absolute;
    box-sizing: border-box;
    transition: 0.2s;
}
#japan-map div div.area div:hover {
    opacity: 0.5;
    transition: 0.2s;
}
#japan-map div div.area span.cell-wrap { display: contents; }

#japan-map {
    display: block;
    width: 777px;
    height: 482px;
    background-color: none;
    margin-left: auto;
    margin-right: auto;
    position: relative;
}
#japan-map p.area-title {
    display: none;
}

/* 北海道・東北 */

#hokkaido-touhoku {
    width: 136px;
    display: block;
    height: 265px;
    position: absolute;
    left: 638px;
}


#hokkaido {
    width: 133px;
    height: 70px;
}
#aomori {
    width: 93px;
    height: 43px;
    left: 21px;
    top: 96px;
}
#akita {
    width: 67px;
    height: 42px;
    left: 3px;
    top: 139px;

}
#iwate {
    width: 67px;
    height: 42px;
    left: 70px;
    top: 139px;
}
#yamagata {
    width: 67px;
    height: 42px;
    top: 181px;
    left: 3px;
}
#miyagi {
    width: 67px;
    height: 42px;
    top: 181px;
    left: 70px;
}
#fukushima {
    width: 67px;
    height: 42px;
    top: 223px;
    left: 70px;
}

/* 関東 */

#kantou {
    width: 158px;
    display: block;
    height: 174px;
    position: absolute;
    top: 265px;
    left: 623px;
    z-index: 2;
}

#ibaraki {
    width: 52px;
    height: 85px;
    top: 0px;
    left: 100px;
}
#tochigi {
    width: 50px;
    height: 42px;
    top: 0px;
    left: 50px;
}
#gunma {
    width: 50px;
    height: 42px;
    top: 0px;
    left: 0px;
}
#saitama {
    width: 100px;
    height: 43px;
    top: 42px;
    left: 0px;
}
#chiba {
    width: 52px;
    height: 84px;
    top: 85px;
    left: 100px;
}
#tokyo {
    width: 100px;
    height: 42px;
    top: 85px;
    left: 0px;
}
#kanagawa {
    width: 67px;
    height: 42px;
    top: 127px;
    left: 0px;
}

/* 中部 */

#tyubu {
    width: 270px;
    height: 211px;
    position: absolute;
    left: 438px;
    top: 223px;
}


#nigata {
    width: 85px;
    height: 42px;
    left: 185px;
}
#toyama {
    width: 67px;
    height: 42px;
    left: 118px;
}
#ishikawa {
    width: 50px;
    height: 57px;
    left: 68px;
}
#fukui {
    width: 68px;
    height: 42px;
    left: 0px;
    z-index: 2;
}
#nagano {
    width: 67px;
    height: 85px;
    left: 118px;
    top: 42px
}
#yamanashi {
    width: 67px;
    height: 42px;
    left: 118px;
    top: 127px;
}
#gifu {
    width: 50px;
    height: 55px;
    left: 68px;
    top: 57px
}
#shizuoka {
    width: 67px;
    height: 42px;
    left: 118px;
    top: 169px;
}
#aichi {
    width: 50px;
    height: 57px;
    top: 112px;
    left: 68px;
}

/* 近畿 */

#kinki {
    width: 186px;
    height: 211px;
    position: absolute;
    left: 320px;
    top: 223px;
}


#kyoto {
    width: 67px;
    height: 84px;
    left: 51px;
}
#shiga {
    width: 68px;
    height: 42px;
    top: 42px;
    left: 118px;
}
#osaka {
    width: 67px;
    height: 85px;
    top: 84px;
    left: 51px;
}
#nara {
    width: 34px;
    height: 85px;
    top: 84px;
    left: 118px;
}
#mie {
    width: 34px;
    height: 85px;
    top: 84px;
    left: 152px;
}
#wakayama {
    width: 113px;
    height: 42px;
    top: 169px;
    left: 61px;
}
#hyougo {
    width: 51px;
    height: 98px;
    left: 0px;
}

/* 中国 */

#tyugoku {
    width: 151px;
    height: 98px;
    position: absolute;
    left: 169px;
    top: 223px;
}

#tottori {
    width: 50px;
    height: 49px;
    left: 101px;
}
#okayama {
    width: 50px;
    height: 49px;
    top: 49px;
    left: 101px;
}
#shimane {
    width: 51px;
    height: 49px;
    left: 50px;
}
#hiroshima {
    width: 51px;
    height: 49px;
    top: 49px;
    left: 50px;
}
#yamaguchi {
    width: 50px;
    height: 98px;
    left: 0px;
}

/* 四国 */

#shikoku {
    width: 184px;
    height: 84px;
    position: absolute;
    left: 169px;
    top: 350px;
}

#kagawa {
    width: 92px;
    height: 42px;
    right: 0px;
}
#ehime {
    width: 92px;
    height: 42px;
    left: 0px;
}
#tokushima {
    width: 92px;
    height: 42px;
    right: 0px;
    top: 42px;
}
#kouchi {
    width: 92px;
    height: 42px;
    left: 0px;
    top: 42px;
}

/* 九州・沖縄 */

#kyusyu {
    width: 152px;
    height: 247px;
    position: absolute;
    left: 0px;
    top: 235px;
}

#fukuoka {
    width: 50px;
    height: 50px;
    left: 101px;
    top: 0px;
}
#saga {
    width: 50px;
    height: 50px;
    left: 51px;
    top: 0px;
}
#nagasaki {
    width: 50px;
    height: 50px;
    left: 1px;
    top: 0px;
}
#oita {
    width: 50px;
    height: 50px;
    left: 101px;
    top: 50px;
}
#kumamoto {
    width: 50px;
    height: 100px;
    left: 51px;
    top: 50px;
}
#miyazaki {
    width: 50px;
    height: 50px;
    left: 101px;
    top: 100px;
}
#kagoshima {
    width: 68px;
    height: 49px;
    left: 83px;
    top: 150px;
}
#okinawa {
    width: 50px;
    height: 50px;
    left: 1px;
    top: 197px;
}


/****************************************
    レスポンシブ

****************************************/
@media screen and (max-width: 776px) {
#japan-map {
    display: flex;
    width: 100%;
    flex-wrap: wrap;
    justify-content: space-around;
    height: auto;
}
#japan-map p.area-title {
    display: inline-block;
    width: 100%;
    font-size: 15px;
    text-align: center;
    margin-top: 1.5em;
    margin-bottom: 1em;
    color: #000000;
}
#hokkaido-touhoku, #kantou, #tyubu, #kinki, #tyugoku, #shikoku, #kyusyu {
    display: block;
    position: static;
    margin: 0 1em 0 1em;
}
#japan-map div div.area {
    display: block;
    position: relative;
}

#hokkaido-touhoku {
    height: calc(265px + 4.5em);
}
#kantou {
    height: calc(174px + 4.5em);
}
#tyubu {
    height: calc(211px + 4.5em);
}
#kinki {
    height: calc(211px + 4.5em);
}
#tyugoku {
    height: calc(98px + 4.5em);
}
#shikoku {
    height: calc(84px + 4.5em);
}
#kyusyu {
    height: calc(247px + 4.5em);
}

} /* レスポンシブ max-776px */



@media screen and (max-width: 500px) {
#japan-map {
    display: block;
    width: 100%;
    height: auto;
}
#hokkaido-touhoku, #kantou, #tyubu, #kinki, #tyugoku, #shikoku, #kyusyu {
    display: flex;
    flex-wrap: wrap;
    width: 100%;
    height: auto;
    position: static;
    margin-left: 0px;
    margin-right: 0px;
}
#japan-map div div.area {
    font-size: 14px;
     display: flex;
    flex-wrap: wrap;
    width: 100%;
}
#japan-map div div.area a,
#japan-map div div.area span.cell-wrap {
    height: auto;
    width: 25%;
    display: block;
}
#japan-map div div.area div {
     display: block;
    border-radius: 0px;
    position: static;
    height: auto;
    font-size: 16px;
    width: 100%;
    padding: 0.5em 0.3em 0.5em 0.3em;
}


} /* レスポンシブ max-500px */

/* 祭り情報の有無による色分け（朱／グレー） */
#japan-map div div.area div.has-data {
    background-color: #C0392B;
    color: #ffffff;
    cursor: pointer;
}
#japan-map div div.area div.no-data {
    background-color: #e8e0d8;
    color: #a89b8d;
}
#japan-map a { color: inherit; text-decoration: none; }
#japan-map div div.area div.has-data:hover {
    opacity: 0.75;
}
</style>"""

    breadcrumb_items = [
        ("全国祭り情報", f"{SITE_BASE_URL}/"),
        ("地図から探す", f"{SITE_BASE_URL}/map.html"),
    ]
    body = f"""{breadcrumb_html(breadcrumb_items)}
<div class="page-header">
  <h1>地図から探す</h1>
  <p>色のついた地域に祭り情報があります（{data_count}地域）</p>
</div>
<div class="container">
  <div id="japan-map" class="clearfix">{region_html}</div>
  <div class="map-legend" style="display:flex;gap:1.5rem;justify-content:center;font-size:0.85rem;color:#555;margin-top:2rem;">
    <span style="display:flex;align-items:center;gap:0.4rem;"><span style="width:16px;height:16px;border-radius:4px;background:#C0392B;"></span> 祭り情報あり</span>
    <span style="display:flex;align-items:center;gap:0.4rem;"><span style="width:16px;height:16px;border-radius:4px;background:#e8e0d8;"></span> 情報なし</span>
  </div>
</div>"""
    footer_html = f'<footer>最終更新: {last_updated}</footer>'
    breadcrumb = breadcrumb_jsonld(breadcrumb_items)
    with open(os.path.join(DOCS_DIR, 'map.html'), 'w', encoding='utf-8') as f:
        f.write(html_page(
            "地図から探す", body, extra_head=map_css + breadcrumb,
            description="日本地図から都道府県別に全国の祭り・花火大会情報を探せます。",
            url_path="map.html", footer=footer_html,
        ))
    print("docs/map.html を生成しました")



def generate_calendar(festivals, last_updated):
    """カレンダーページ：月別タブ"""
    months_data = {}
    for f in festivals:
        ds = f.get('date_start', '')
        if not ds:
            continue
        try:
            m = datetime.strptime(ds, '%Y-%m-%d').month
            months_data.setdefault(m, []).append(f)
        except:
            pass

    calendar_breadcrumb_items = [
        ("全国祭り情報", f"{SITE_BASE_URL}/"),
        ("カレンダー", f"{SITE_BASE_URL}/calendar.html"),
    ]
    calendar_breadcrumb = breadcrumb_jsonld(calendar_breadcrumb_items)

    if not months_data:
        body = f'{breadcrumb_html(calendar_breadcrumb_items)}<div class="container"><p>データがありません</p></div>'
        with open(os.path.join(DOCS_DIR, 'calendar.html'), 'w', encoding='utf-8') as f:
            f.write(html_page(
                "カレンダー", body, extra_head=calendar_breadcrumb,
                description="月別カレンダーで全国の祭り・花火大会の開催時期をチェックできます。",
                url_path="calendar.html",
            ))
        return

    sorted_months = sorted(months_data.keys())
    tabs = ''.join(
        f'<button class="month-tab{" active" if i==0 else ""}" id="tab-{m}" role="tab" '
        f'aria-selected="{"true" if i==0 else "false"}" aria-controls="month-{m}" '
        f'tabindex="{0 if i==0 else -1}" onclick="showMonth({m})">{m}月</button>'
        for i, m in enumerate(sorted_months)
    )
    sections = ''
    for i, m in enumerate(sorted_months):
        month_fests = sorted(months_data[m], key=lambda x: x.get('date_start',''))
        if i == 0:
            cards = ''.join(festival_card_html(f, index=j) for j, f in enumerate(month_fests))
        else:
            cards = ''.join(festival_card_html(f) for f in month_fests)
        active = ' active' if i == 0 else ''
        hidden_attr = '' if i == 0 else ' hidden'
        sections += (
            f'<div class="month-section{active}" id="month-{m}" role="tabpanel" '
            f'aria-labelledby="tab-{m}" tabindex="0"{hidden_attr}><div class="card-grid">{cards}</div></div>'
        )

    js = """<script>
function showMonth(m) {
  document.querySelectorAll('.month-section').forEach(el => { el.classList.remove('active'); el.hidden = true; });
  document.querySelectorAll('.month-tab').forEach(el => { el.classList.remove('active'); el.setAttribute('aria-selected', 'false'); el.tabIndex = -1; });
  const panel = document.getElementById('month-' + m);
  panel.classList.add('active');
  panel.hidden = false;
  event.target.classList.add('active');
  event.target.setAttribute('aria-selected', 'true');
  event.target.tabIndex = 0;
}
document.addEventListener('DOMContentLoaded', function() {
  const tablist = document.querySelector('.month-tabs');
  if (!tablist) return;
  tablist.addEventListener('keydown', function(e) {
    const tabs = Array.from(document.querySelectorAll('.month-tab'));
    const currentIndex = tabs.indexOf(document.activeElement);
    if (currentIndex === -1) return;
    let newIndex = null;
    if (e.key === 'ArrowRight') newIndex = (currentIndex + 1) % tabs.length;
    else if (e.key === 'ArrowLeft') newIndex = (currentIndex - 1 + tabs.length) % tabs.length;
    else if (e.key === 'Home') newIndex = 0;
    else if (e.key === 'End') newIndex = tabs.length - 1;
    if (newIndex !== null) {
      e.preventDefault();
      tabs[newIndex].focus();
      tabs[newIndex].click();
    }
  });
});
</script>"""

    body = f"""{breadcrumb_html(calendar_breadcrumb_items)}
<div class="page-header">
  <h1>月別カレンダー</h1>
  <p>開催月を選んで祭りを探す</p>
</div>
<div class="container">
  <div class="month-tabs" role="tablist" aria-label="開催月で絞り込む">{tabs}</div>
  {sections}
</div>"""
    footer_html = f'<footer>最終更新: {last_updated}</footer>'
    with open(os.path.join(DOCS_DIR, 'calendar.html'), 'w', encoding='utf-8') as f:
        f.write(html_page(
            "カレンダー", body, extra_head=js + calendar_breadcrumb,
            description="月別カレンダーで全国の祭り・花火大会の開催時期をチェックできます。",
            url_path="calendar.html", footer=footer_html,
        ))
    print("docs/calendar.html を生成しました")


def generate_prefecture_pages(festivals, last_updated):
    out_dir = os.path.join(DOCS_DIR, 'prefecture')
    os.makedirs(out_dir, exist_ok=True)
    current_year = datetime.now().year
    prefectures = set(f.get('prefecture','') for f in festivals if f.get('prefecture'))
    for pref in prefectures:
        pref_festivals = sorted(
            [f for f in festivals if f.get('prefecture') == pref],
            key=lambda x: x.get('date_start') or '9999'
        )
        cards = ''.join(festival_card_html(f, index=i) for i, f in enumerate(pref_festivals))
        page_title = f"{pref}の祭り情報【{current_year}年】"
        breadcrumb_items = [
            ("全国祭り情報", f"{SITE_BASE_URL}/"),
            (f"{pref}の祭り情報", f"{SITE_BASE_URL}/prefecture/{quote(pref)}.html"),
        ]
        body = f"""{breadcrumb_html(breadcrumb_items)}
<div class="page-header">
  <h1>{page_title}</h1>
  <p>{len(pref_festivals)}件の祭りが見つかりました</p>
</div>
<div class="container">
  <div class="card-grid">{cards}</div>
  <a class="badge-link" href="../index.html">← トップへ戻る</a>
</div>"""
        footer_html = f'<footer>最終更新: {last_updated}</footer>'
        nav = NAV_HTML.replace('href="../', 'href="../')
        og_image_filename = select_image_filename(pref_festivals[0]) if pref_festivals else None
        with open(os.path.join(out_dir, f'{pref}.html'), 'w', encoding='utf-8') as f:
            breadcrumb = breadcrumb_jsonld(breadcrumb_items)
            f.write(html_page(
                page_title, body, nav=nav,
                extra_head=event_jsonld(pref_festivals) + breadcrumb,
                description=f"{pref}の祭り・花火大会情報【{current_year}年】を{len(pref_festivals)}件掲載。開催日程・場所・アクセスなど最新情報をまとめています。",
                url_path=f"prefecture/{pref}.html", footer=footer_html,
                og_image_filename=og_image_filename,
                geo_region=PREFECTURE_ISO.get(pref), geo_placename=pref,
            ))
    print(f"都道府県ページを {len(prefectures)} 件生成しました")


def generate_month_pages(festivals, last_updated):
    out_dir = os.path.join(DOCS_DIR, 'month')
    os.makedirs(out_dir, exist_ok=True)
    current_year = datetime.now().year
    months_data = {}
    for f in festivals:
        ds = f.get('date_start', '')
        if not ds:
            continue
        try:
            m = datetime.strptime(ds, '%Y-%m-%d').month
            months_data.setdefault(m, []).append(f)
        except:
            pass
    for m, fests in months_data.items():
        sorted_fests = sorted(fests, key=lambda x: x.get('date_start',''))
        cards = ''.join(festival_card_html(f, index=i) for i, f in enumerate(sorted_fests))
        page_title = f"{m}月の祭り情報【{current_year}年】"
        breadcrumb_items = [
            ("全国祭り情報", f"{SITE_BASE_URL}/"),
            ("カレンダー", f"{SITE_BASE_URL}/calendar.html"),
            (f"{m}月の祭り情報", f"{SITE_BASE_URL}/month/{m}.html"),
        ]
        body = f"""{breadcrumb_html(breadcrumb_items)}
<div class="page-header">
  <h1>{page_title}</h1>
  <p>{len(fests)}件の祭りが見つかりました</p>
</div>
<div class="container">
  <div class="card-grid">{cards}</div>
  <a class="badge-link" href="../calendar.html">← カレンダーへ戻る</a>
</div>"""
        footer_html = f'<footer>最終更新: {last_updated}</footer>'
        nav = NAV_HTML
        breadcrumb = breadcrumb_jsonld(breadcrumb_items)
        og_image_filename = select_image_filename(sorted_fests[0]) if sorted_fests else None
        with open(os.path.join(out_dir, f'{m}.html'), 'w', encoding='utf-8') as f:
            f.write(html_page(
                page_title, body, nav=nav,
                extra_head=event_jsonld(sorted_fests) + breadcrumb,
                description=f"{m}月に開催される全国の祭り・花火大会【{current_year}年】を{len(fests)}件掲載。日程・場所など最新情報をまとめています。",
                url_path=f"month/{m}.html", footer=footer_html,
                og_image_filename=og_image_filename,
            ))
    print(f"月別ページを {len(months_data)} 件生成しました")


def generate_sitemap(festivals, last_updated):
    """検索エンジン向けの sitemap.xml を docs/ 直下に生成する"""
    lastmod = (last_updated or '')[:10] or datetime.now().strftime('%Y-%m-%d')

    # トップページ・カレンダー・地図は1日複数回更新されるため changefreq=daily・priority高め、
    # 都道府県・月別ページは相対的に更新頻度が低いため changefreq=weekly・priority中程度とし、
    # クローラーが優先度の高いページを見分けやすくする。
    top_paths = ['', 'calendar.html', 'map.html']
    prefectures = sorted(set(f.get('prefecture', '') for f in festivals if f.get('prefecture')))
    prefecture_paths = [f'prefecture/{pref}.html' for pref in prefectures]

    months = set()
    for f in festivals:
        try:
            months.add(datetime.strptime(f.get('date_start', ''), '%Y-%m-%d').month)
        except ValueError:
            pass
    month_paths = [f'month/{m}.html' for m in sorted(months)]

    paths = (
        [(p, 'daily', '0.8') for p in top_paths]
        + [(p, 'weekly', '0.6') for p in prefecture_paths + month_paths]
    )

    urls = '\n'.join(
        f'  <url><loc>{SITE_BASE_URL}/{quote(path)}</loc><lastmod>{lastmod}</lastmod>'
        f'<changefreq>{changefreq}</changefreq><priority>{priority}</priority></url>'
        for path, changefreq, priority in paths
    )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'{urls}\n'
        '</urlset>\n'
    )
    with open(os.path.join(DOCS_DIR, 'sitemap.xml'), 'w', encoding='utf-8') as f:
        f.write(xml)
    print(f"sitemap.xml を生成しました（{len(paths)}件のURL）")


def generate_404(festivals):
    """GitHub Pages が自動で使うカスタム404ページ。存在しないURLへのアクセス時に
    サイト内の主要な行き先（ホーム・地図・カレンダー・都道府県一覧）へ誘導する。
    """
    prefectures = sorted(set(f.get('prefecture', '') for f in festivals if f.get('prefecture')))
    pref_links = ''.join(
        f'<a class="badge-link" href="prefecture/{p}.html">{p}</a>'
        for p in prefectures
    )
    body = f"""<div class="page-header">
  <h1><span aria-hidden="true">🎉</span> ページが見つかりません</h1>
  <p>お探しのページは移動または削除された可能性があります。</p>
</div>
<p class="content-link"><a href="index.html"><span aria-hidden="true">🏠</span> ホームへ戻る</a> ｜ <a href="map.html"><span aria-hidden="true">🗺️</span> 地図から探す</a> ｜ <a href="calendar.html"><span aria-hidden="true">📅</span> カレンダーから探す</a></p>
<h2>都道府県から探す</h2>
<div class="badge-links">{pref_links}</div>"""
    html_out = html_page(
        "ページが見つかりません", body,
        extra_head='<meta name="robots" content="noindex">',
        url_path="404.html",
    )
    with open(os.path.join(DOCS_DIR, '404.html'), 'w', encoding='utf-8') as f:
        f.write(html_out)
    print("docs/404.html を生成しました")


def generate_robots_txt():
    """検索エンジンのクローラー向けに robots.txt を docs/ 直下に生成する"""
    content = (
        'User-agent: *\n'
        'Allow: /\n'
        f'Sitemap: {SITE_BASE_URL}/sitemap.xml\n'
    )
    with open(os.path.join(DOCS_DIR, 'robots.txt'), 'w', encoding='utf-8') as f:
        f.write(content)
    print("robots.txt を生成しました")


def generate_manifest():
    """スマートフォンでの「ホーム画面に追加」に対応する Web App Manifest を生成する。
    既存のfaviconと同じ絵文字インラインSVGをアイコンとして再利用し、新規画像アセットは追加しない。
    """
    manifest = {
        "name": "全国祭り情報",
        "short_name": "祭り情報",
        "description": "全国の祭り・花火大会情報をまとめてチェック。開催日程・場所・料金・アクセスなど最新情報を随時更新中。",
        "start_url": f"{SITE_BASE_URL}/",
        "scope": f"{SITE_BASE_URL}/",
        "display": "standalone",
        "lang": "ja",
        "background_color": "#FAF7F2",
        "theme_color": "#C0392B",
        "icons": [
            {"src": FAVICON_HREF, "sizes": "any", "type": "image/svg+xml", "purpose": "any"}
        ],
    }
    with open(os.path.join(DOCS_DIR, 'manifest.json'), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print("manifest.json を生成しました")


if __name__ == '__main__':
    data = load_data()
    festivals = data.get('festivals', [])
    last_updated = data.get('last_updated', '未更新')
    generate_index(festivals, last_updated)
    generate_map(festivals, last_updated)
    generate_calendar(festivals, last_updated)
    generate_prefecture_pages(festivals, last_updated)
    generate_month_pages(festivals, last_updated)
    generate_404(festivals)
    generate_sitemap(festivals, last_updated)
    generate_robots_txt()
    generate_manifest()
    print("HTML生成完了")
