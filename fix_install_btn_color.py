# -*- coding: utf-8 -*-
import sys
import shutil
import datetime
import os

if len(sys.argv) < 3:
    print("エラー: 対象フォルダと対象ファイル名を指定してください")
    sys.exit(1)

TARGET_DIR = sys.argv[1]
FILE_NAME = sys.argv[2]
HTML_PATH = os.path.join(TARGET_DIR, FILE_NAME)

if not os.path.exists(HTML_PATH):
    print(f"エラー: {HTML_PATH} が見つかりません")
    sys.exit(1)

with open(HTML_PATH, "r", encoding="utf-8") as f:
    content = f.read()

find = '<button id="installBtn" class="linkBtn" style="display:none;">📲 ホーム画面に追加してアプリのように使う</button>'
if find not in content:
    print("エラー: 置換対象が見つかりませんでした")
    sys.exit(1)

timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
backup_path = os.path.join(TARGET_DIR, f"{FILE_NAME}.backup_{timestamp}")
shutil.copy(HTML_PATH, backup_path)
print(f"バックアップを作成しました: {backup_path}")

replace = '<button id="installBtn" class="linkBtn" style="display:none; color:#ffffff; font-size:16px; font-weight:800; text-decoration:underline;">📲 ホーム画面に追加してアプリのように使う</button>'
content = content.replace(find, replace)

with open(HTML_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("色・サイズの修正: OK")
