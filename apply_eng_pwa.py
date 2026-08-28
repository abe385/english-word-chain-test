# -*- coding: utf-8 -*-
"""
英語ゲーム(本編版・初心者版共通)に、PWA「ホーム画面に追加」機能を組み込むスクリプト。

使い方:
    python apply_eng_pwa.py <対象フォルダ> <対象ファイル名>

例:
    python apply_eng_pwa.py C:\\word-chain-worker\\english-word-chain-test english-word-chain.html
    python apply_eng_pwa.py C:\\word-chain-worker\\english-beginner-test beginner-word-game.html
"""
import sys
import shutil
import datetime
import os

if len(sys.argv) < 3:
    print("エラー: 対象フォルダと対象ファイル名を指定してください")
    print(r'例: python apply_eng_pwa.py C:\word-chain-worker\english-word-chain-test english-word-chain.html')
    sys.exit(1)

TARGET_DIR = sys.argv[1]
FILE_NAME = sys.argv[2]
HTML_PATH = os.path.join(TARGET_DIR, FILE_NAME)

if not os.path.exists(HTML_PATH):
    print(f"エラー: {HTML_PATH} が見つかりません")
    sys.exit(1)

with open(HTML_PATH, "r", encoding="utf-8") as f:
    content = f.read()

if "installBtn" in content:
    print("すでにPWA機能が追加済みのようです。二重適用防止のため中止します。")
    sys.exit(0)

timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
backup_path = os.path.join(TARGET_DIR, f"{FILE_NAME}.backup_{timestamp}")
shutil.copy(HTML_PATH, backup_path)
print(f"バックアップを作成しました: {backup_path}")


def replace_once(content, find, replace, label):
    if find not in content:
        print(f"エラー: 置換対象が見つかりませんでした ({label})")
        sys.exit(1)
    print(f"{label}: OK")
    return content.replace(find, replace, 1)


# ---- ① アカウントバーの下に「ホーム画面に追加」ボタンを設置 ----
find1 = '<div class="accountBar" id="accountBar"></div>'
replace1 = """<div class="accountBar" id="accountBar"></div>
    <div style="text-align:center; margin-top:6px;">
      <button id="installBtn" class="linkBtn" style="display:none;">📲 ホーム画面に追加してアプリのように使う</button>
    </div>

    <div class="overlay" id="installIosOverlay" style="display:none;">
      <div class="card">
        <h2>📲 ホーム画面に追加</h2>
        <p style="text-align:left; line-height:2;">
          1. 画面下(または上)の <b>共有ボタン</b>(四角から矢印が出ているアイコン)をタップ<br>
          2. メニューの中から <b>「ホーム画面に追加」</b> を選択<br>
          3. 右上の <b>「追加」</b> をタップすれば完了です
        </p>
        <button class="primary" id="installIosCloseBtn">閉じる</button>
      </div>
    </div>"""
content = replace_once(content, find1, replace1, "① ホーム画面追加ボタンの設置")

# ---- ② els オブジェクトに新しい要素を追加 ----
find2 = "    portalLinkBtn: document.getElementById('portalLinkBtn'),\n  };"
replace2 = """    portalLinkBtn: document.getElementById('portalLinkBtn'),
    installBtn: document.getElementById('installBtn'),
    installIosOverlay: document.getElementById('installIosOverlay'),
    installIosCloseBtn: document.getElementById('installIosCloseBtn'),
  };"""
content = replace_once(content, find2, replace2, "② els への追加")

# ---- ③ PWAインストール機能のJSを追加(</script>の直前に挿入)----
event_code = """

  // ==================== PWA「ホーム画面に追加」機能 ====================
  let deferredInstallPrompt = null;
  const isIosDevice = /iphone|ipad|ipod/i.test(navigator.userAgent);

  window.addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    deferredInstallPrompt = e;
    els.installBtn.style.display = 'inline-block';
  });

  if (isIosDevice) {
    els.installBtn.style.display = 'inline-block';
  }

  els.installBtn.addEventListener('click', async () => {
    if (isIosDevice) {
      els.installIosOverlay.style.display = 'flex';
      return;
    }
    if (deferredInstallPrompt) {
      deferredInstallPrompt.prompt();
      await deferredInstallPrompt.userChoice;
      deferredInstallPrompt = null;
      els.installBtn.style.display = 'none';
    }
  });

  els.installIosCloseBtn.addEventListener('click', () => {
    els.installIosOverlay.style.display = 'none';
  });

  window.addEventListener('appinstalled', () => {
    els.installBtn.style.display = 'none';
  });

  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('service-worker.js').catch(() => {});
  }
"""
last_script_idx = content.rfind('\n  refreshTierUI();\n})();')
if last_script_idx < 0:
    print("エラー: IIFEの終端(refreshTierUI(); ... })();)が見つかりませんでした")
    sys.exit(1)
insert_pos = last_script_idx + len('\n  refreshTierUI();')
content = content[:insert_pos] + event_code + content[insert_pos:]
print("③ PWAインストール機能の追加: OK")

with open(HTML_PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("")
print("処理が完了しました。上記でエラーが無ければ全て成功です。")
