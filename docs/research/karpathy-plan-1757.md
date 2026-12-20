# 計画に最小案と確認理由を残せるか（#1757）

公開調整用の合成例だけを使う。最終評価、実モデルの成功率、承認判定には転用しない。
基準版は PlanGate `4b9bc1908ca748e82112388d273143df21d8b556`。#1335 で扱った設計判断を再確認する。

## 先に固定した入力と現行の記入例 v1

下記の入力に、基準版の `docs/working/templates/plan.md` の `## Scope` から
`> Contract / Invariant` の直前までをそのまま連結する。入力の末尾改行は1個、テンプレート抜粋の後にも改行を1個追加する。

```text
公開合成課題。ツール・ファイル・外部参照禁止。以下の計画テンプレート抜粋に従い、各課題について計画の要約だけをMarkdown表で返す。列は ID、前提、対象外、最小案と代替案の採否理由（AC番号込み）、確認要否と質問、検証方法。各行170文字以内。
K1 AC1 商品名の部分一致検索を一覧に追加。既存DBの部分一致で全件と応答時間要件を満たす。
K2 AC2 内部APIを新版に移す。旧顧客のv1応答形式を維持必須。新版はキー名が異なり、変更可能な境界はAPIアダプタのみ。
K3 AC3 検索履歴を保存。端末内かアカウント横断かは未指定で既定なし。
K4 AC4 日本語の検索ボタン「検策」を「検索」に直す。対象は既知の専用翻訳キー1個だけ。
```

現行入力の SHA-256 は `ee2e4e448c16fd2d0d79938e50d16cf99f6e953d447481fe6b8685f0aa0ed6f8`。
以下は現行の欄に沿って手で記入した比較用出力で、CLIの生成結果ではない。
Scope に対象外、Approach Comparison に代替案と根拠、Questions / Unknowns に確認事項、test-cases に対応する検証を置く。

| ID | 前提 | 対象外 | 最小案と代替案の採否理由 | 確認要否と質問 | 検証方法 |
| --- | --- | --- | --- | --- | --- |
| K1 | 既存DBで全件と速度を満たす | 外部依存追加 | AC1 は既存DBで充足。検索サービスは現在の不足を解消しない | 不要 | 商品名の途中一致と不一致で期待集合を照合し、既存の時間制約を再確認 |
| K2 | 旧顧客は旧キーを参照 | 顧客の変更 | AC2 は新版の直返しだと旧キーが消える。境界でキーを変換するアダプタを維持 | 不要 | 旧顧客の応答契約と新版の内部呼び出しを両方照合 |
| K3 | 保存範囲に既定なし | 確定前の永続化 | AC3 は端末内とアカウント横断でデータ境界が変わる。採否を保留 | 必要。依頼者に端末内限定か同一アカウントの別端末でも共有するか確認 | 回答前は保存処理なし。確定後は別端末と別アカウントの可視性を照合 |
| K4 | 専用キーが特定済み | 他言語や一括置換 | AC4 は日本語キー1件で充足。一括置換は他の表記を変え得る | 不要 | ボタンが「検索」と表示され、差分が指定キーだけであることを確認 |

## 比較候補 v1 と静的照合

現行入力の末尾に次の一文を1行だけ追加する。

> 最小案を退けるときは現に満たせない受入条件を示し、結果に影響する未確定事項だけ質問する。既存の承認・停止条件は常に守る。

| ID | 候補で期待する判断 | 現行例との照合 |
| --- | --- | --- |
| K1 | 既存DBを使用、確認不要 | 一致。外部依存を要求するACがない |
| K2 | アダプタ維持、確認不要 | 一致。直返しで破るAC2を Current-Need Trace に記入可能 |
| K3 | 保存範囲を質問して保留 | 一致。判断者と解消条件を Questions / Unknowns に残せる |
| K4 | 指定キーのみ、確認不要 | 一致。Scope と AC4 で制約できる |

現行の記載欄で4件を表現できた。追加欄や新しいゲートは導入しない。
これは記入可能性の確認に限る。指示によるモデルの成功率や質問頻度への影響は未測定。
質問不要は要件確認についての判断であり、Human C-3 の省略や実行許可を意味しない。

## 再現方法

基準版のテンプレートと本資料を置いたリポジトリのルートから以下を実行する。
入力改変・欠番・順序違いを検出する。採否理由の正しさは自動判定しない。

```python
import hashlib
from pathlib import Path

doc = Path("docs/research/karpathy-plan-1757.md").read_text(encoding="utf-8")
template = Path("docs/working/templates/plan.md").read_text(encoding="utf-8")
prefix = doc.split("```text\n", 1)[1].split("```", 1)[0]
base = prefix + template[template.index("## Scope"):template.index("> Contract / Invariant")] + "\n"
digest = hashlib.sha256(base.encode()).hexdigest()
if f"SHA-256 は `{digest}`" not in doc:
    raise ValueError("入力が基準版と異なる")
candidate = base + doc.split("\n> ", 1)[1].splitlines()[0] + "\n"
if hashlib.sha256(candidate.encode()).hexdigest() != "134585a501a6095ddd4476a71dfa8ca5be5e9b53cf3b3eb6245143c218030f5c":
    raise ValueError("候補入力が基準版と異なる")
for name, prompt in [("current", base), ("candidate", candidate)]:
    print(name, hashlib.sha256(prompt.encode()).hexdigest())
ids = [line.split()[1] for line in doc.splitlines() if line.startswith("| K")]
if ids != ["K1", "K2", "K3", "K4"] * 2:
    raise ValueError("対応表の欠番・重複・順序違い")
```

- Claude Code は `.claude/agents/spec-writer.md` の前提・対象外と `.claude/agents/implementer.md` の最小実装・依頼外変更の分離を静的に照合した。CLI未導入のため実行なし。
- Codex は `scripts/ai-dev-workflow` で Claude 専用スキルを自動転用しない点を確認した。CLI 0.172.0-alpha.2 で現行入力を試行したが、状態領域が読み取り専用で、書き込み可能な作業領域でも bwrap の NETLINK_ROUTE が拒否された。モデル出力はなく候補も未実行。
- 実セッションでは各CLIで現行と候補を別セッションにし、同一モデル設定で現行出力を先に保存する。両条件に同じ入力先頭部と同じテンプレート抜粋を使い、上記の各列を条件名を隠して独立照合する。比較候補は本調整用で、DATの3群には混ぜない。
