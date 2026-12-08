# HO パッチ案: sync-plugin-plangate.yml に v2 の監視パスを足す（Q-1 / D-002）

> **2026-12-07: P1 では不要（D-007）。適用しないこと。** P1 は Plugin 配布を行わないため、この差分案は P2（Plugin 配布）の入力として残す。P2 で適用する場合は、review-external.md の R-004 / R-020 / R-030（判定を porcelain にする件）と合わせて作り直す。

> **適用は Human**。対象 `.github/workflows/sync-plugin-plangate.yml` は HO パスで、AI は編集しない。
> 基準: `6378f57d` の同ファイル。行番号ではなく前後の行で位置を示す。

## 差分

`on.push.paths` と `on.pull_request.paths` の両方で、`'scripts/ai-loop/**'` の直後に 1 行足す。

```diff
       - 'docs/workflows/ai-loop/**'
       - 'scripts/ai-loop/**'
+      - 'scripts/ai-loop-v2/**'
       - 'scripts/_ai_loop_link_rewrite.py'
```

（push 側・pull_request 側で計 2 箇所）

## 新スキル正本のパス

`.agents/skills/ai-loop-v2-preview/**` は既存の `'.agents/skills/**'` に含まれるため追加不要。

## 適用のタイミング

本 PBI の exec PR（同期セクション追加）と同じ PR に Human が commit するか、exec PR の merge 前に別 PR で入れる。どちらでも、v2 を配布対象にした時点以降は `scripts/ai-loop-v2/**` の変更で drift-check が起動する。

## 適用後の確認

```sh
grep -c "scripts/ai-loop-v2/\*\*" .github/workflows/sync-plugin-plangate.yml   # 2 なら成功
```

加えて、`scripts/ai-loop-v2/` だけを触る PR で `sync-plugin-plangate / drift-check` が実行されることを Checks で確認する。

## 未適用のときに残るもの

ta-26 の新 TC（Test job で毎回実行）が drift を検出するため、配布物の欠落は PR で FAIL になる。ただし drift-check job の「sync を実行してコミットせよ」という案内は出ない。
