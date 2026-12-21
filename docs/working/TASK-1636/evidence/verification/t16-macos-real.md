# T-16: macOS 実機 1 周（fixture）

- 実行日: 2026-12-15 / 対象 commit: `6ef6de63` / `uname`: Darwin 25.6.0 / `/tmp -> private/tmp`
- スクリプト: スクラッチパッドの `t16-macos.sh`（実 `~/.claude` には触れない。fixture は `mktemp -d /tmp/...`）

## case A: 実 `/tmp` 配下を正規化せずに target（TC-E01 の実機版）

| 操作 | rc | 結果 |
| --- | --- | --- |
| `--claude --target /tmp/t16a.*/.claude` | 0 | `summary: copied=203 updated=0 protected=0` |
| 同じ導入をもう一度（`--force` なし） | 0 | 既存は `protected existing`（上書きなし） |
| `--claude --uninstall` | 0 | 配布ファイルを全件 `deleted`。残存は `plangate-owned-v2.json` の 1 件 |

撤去後に `plangate-owned-v2.json` が残るのは `e683fd4d` と同じ挙動（撤去処理は manifest 自体を消さない）。本変更による退行ではない。

## case B: dotfiles 構成（`home/.claude -> dotfiles/claude`、親も `/tmp` 経由）

| 操作 | rc | 結果 |
| --- | --- | --- |
| `--claude --target home/.claude` | 0 | 解決先 `dotfiles/claude` に配置 |
| `--claude --force` | 0 | 更新 |
| `--claude --uninstall` | 0 | 配布ファイルを撤去 |

- 利用者ファイル `dotfiles/claude/my-note.md` は残存（内容不変）
- `home/.claude` は symlink のまま
- `dotfiles/` の外への書き込み: 0 件

## 判定

PASS。OS の配置（`/tmp` の symlink、dotfiles 型の symlink target）由来の失敗はなかった。
