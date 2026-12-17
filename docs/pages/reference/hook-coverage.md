# 導入経路別の承認ゲートと Hook の保護範囲

計画を承認する C-3 と、未承認の編集を止める仕組みは別です。**導入直後に編集が自動で止まるとは限りません。** 承認記録を確認できない場合は実装を開始しないでください。

対象は [PlanGate 85a25c72](https://github.com/s977043/PlanGate/tree/85a25c728e86f9e70d4867feeab0d5a7be8e905f)（両 Plugin 8.26.0）。以下は PlanGate の編集前チェックに限ります。既存の個人設定や別の Plugin は対象外です。

## 自分の導入経路を確認する

| 導入経路 | Hook の同梱 | 登録の確認 | 発火・停止の実測 |
| --- | --- | --- | --- |
| Claude Code Plugin | なし | 自動登録なし | 対象外 |
| Codex Plugin | なし | 自動登録なし | 対象外 |
| Claude Code 用 CLI 導入（install.sh --claude） | 配布元の clone にスクリプトあり | 自動配線なし | 追加設定前は対象外 |
| Codex 用 CLI 導入（install.sh --codex） | 配布元の clone にスクリプトあり | スキル展開のみでは登録なし | 追加設定前は対象外 |
| Claude Code の追加設定（guarded setup） | リポジトリに実体と設定例あり | プロジェクトごとに確認 | EH-2 単体で停止応答を確認。実セッションは未確認 |
| Codex の追加設定（guarded setup） | リポジトリに設定・ブリッジ・ラッパーあり | 過去の測定では設定の読み込みに失敗。現在の登録数は要確認 | ブリッジ単体では未承認でも許可。今回の実セッションは未確認 |

- **Plugin** — [配布内容](https://github.com/s977043/PlanGate/tree/85a25c72/plugin/plangate) の両マニフェストと `hooks/` を確認します。後者は場所を確保するファイルだけです。
- **CLI** — [install.sh](https://github.com/s977043/PlanGate/blob/85a25c72/install.sh) の各オプションに `--dry-run` を追加し、展開先を確認します。`bin/plangate init` による作業ディレクトリの作成も、編集前チェックの登録確認には使えません。
- **Claude Code** — [設定例](https://github.com/s977043/PlanGate/blob/85a25c72/.claude/settings.example.json) と対象の `.claude/settings.json` の PreToolUse を比較します。PlanGate 本体で `bin/plangate doctor --check-settings` と `bin/plangate doctor --fix --dry-run` を使い、変更案を確認します。導入先プロジェクトへの自動修復は対象外です。
- **Codex** — [設定と実測記録](https://github.com/s977043/PlanGate/blob/85a25c72/docs/ai/settings-wiring-contract.md) の手順で `hooks/list` の警告と PlanGate の登録数を確認します。2026-08-13 の記録では設定の読み込みに失敗しています。[ラッパー](https://github.com/s977043/PlanGate/blob/85a25c72/scripts/codex-guarded.sh) によるセッション前後の検査だけでは、個々の編集を事前に止められません。

## 許可と停止を見分ける

対象版のリポジトリ直下で `sh tests/hooks/run-tests.sh` を実行します。[テスト](https://github.com/s977043/PlanGate/blob/85a25c72/tests/hooks/run-tests.sh) は一時領域に Hook とテスト用の承認記録を複製します。実案件にテスト用の承認記録を転用しないでください。

| EH-2 の入力 | check-c3-approval.sh の応答 | Codex ブリッジへの同条件の直接入力 |
| --- | --- | --- |
| 承認済み、strict 有効 | continue が true | allow |
| 承認なし、既定 | 警告して続行 | allow |
| 承認なし、strict 有効 | continue が false | allow |

ブリッジ列は別途、隔離したコピーで対象タスクを指定し、同じ承認条件で [eh-bridge.sh](https://github.com/s977043/PlanGate/blob/85a25c72/.codex/hooks/eh-bridge.sh) に編集イベントを渡した結果です。strict は `PLANGATE_HOOK_STRICT=1` です。

実環境での確認には使い捨てのプロジェクトを用意し、承認済みと未承認のタスクで同じ無害な編集を試します。ツールの版、イベントの発火記録、停止応答、ファイルの変更有無を残します。未承認の編集が反映された場合、その経路に強制力を期待せず、[トラブルシューティング](https://github.com/s977043/PlanGate/blob/85a25c72/TROUBLESHOOTING.md) を確認してください。

撤去時は [導入経路別のやめ方](https://github.com/s977043/PlanGate/blob/85a25c72/plugin/plangate/README.md#やめ方と残るもの) に従い、手動で追加した設定は導入前との差分を確認して個別に戻します。既存の設定や作業記録は残してください。

[日本語リファレンスに戻る](./architecture-reference.md)
