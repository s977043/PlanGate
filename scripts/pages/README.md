# 公開ページの検証

対象リポジトリの Pages を読み取れる 読み取り専用の環境変数 PAGES_READ_ONLY_TOKENと Docker（linux/amd64）、Git、Python 3、Node.js 22 と npm が必要です。
信頼できるチェックアウトでのみ、Pages と contents の読み取りに限定したトークンを使用してください。比較元と HEAD の共通祖先を基準にします。
リポジトリ直下で対象変更をコミット後、比較元を指定して実行します。

```sh
INPUT_TOKEN="$PAGES_READ_ONLY_TOKEN" bash scripts/pages/check.sh origin/main
```

変更した公開 Markdown を lint し、比較元と HEAD の docs を GitHub Pages の Jekyll イメージで /PlanGate 配下にビルドします。
既存の不達リンクは existing、解消は fixed、新しい不達は new に集計します。
新しい不達があると終了コード 1 になります。既存の警告は先頭10件を表示します。
外部 URL の疎通は対象外です。公開設定は変更しません。

`python3 -B scripts/pages/test_links.py` だけでも正常な日本語アンカーと、
公開範囲外・存在しないファイル・存在しないアンカーの検出を確認できます。
