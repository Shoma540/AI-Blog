# AI-Blog：全国祭り情報

Claude Code Routines により毎日自動更新される全国祭り情報サイトです。

## 公開URL
（ドメイン確定後に記載）

## 更新スケジュール
毎日 08:00 / 12:00 / 16:00 / 17:00 / 18:00（日本時間）

## ディレクトリ構成
- data/         : 祭りデータ（JSON）
- docs/         : 公開用HTMLページ（GitHub Pages）
- admin/        : 管理画面（ローカルのみ）

## 連携サービス
- GitHub Pages（公開ブログ）
- Instagram自動投稿

## Python 実行環境

他のプロジェクトの依存関係との競合を避けるため、専用の仮想環境を使用します。
Windows PowerShell で、このリポジトリのフォルダーから実行してください。

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

スクリプトや自動実行の設定では、共用の `python` の代わりに、この環境の Python を指定します。

```powershell
.\.venv\Scripts\python.exe scripts/generate_html.py
```

`py` が利用できない場合は、インストール済み Python 3.14 の実行ファイルの絶対パスを使用してください。
直接依存するパッケージは `requirements.txt` に検証済みバージョンを固定しています。
