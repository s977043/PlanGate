# 初めての計画を作る（Claude Code / Codex）

[English quickstart](./first-plan-en.md)

「同じ通知が 2 回届く」という相談を、実装前に確認できる計画とテストに変えてみましょう。目標は **導入後 10 分以内**に 3 ファイルを確認することです。生成時間は環境によって変わります。

[Getting Started](./getting-started.md) の Marketplace 経由で PlanGate を導入し、利用するツールにログイン済みの方が対象です。新しいセッションでプラグインが有効なことを確認します。上流の CLI や外部の通知サービスは使いません。

## 1. 練習用リポジトリを作る

ターミナルで以下を実行します。両方試す場合はツールごとに新しく作ってください。ここから時間を計ります。

```sh
cd "$(mktemp -d)" || exit 1
git init -q
pwd
mkdir -p docs/working/TASK-0001
cat > docs/working/TASK-0001/pbi-input.md <<'PBI'
# 通知の重複防止
同一イベントIDの再送で通知が重複する。重複排除は1回の deliver 呼び出し（1バッチ）内に限る。
外部API、永続化、並行処理は対象外。ローカルの配列で検証する。

- AC-1: 同じ呼び出しの A,A は A、間に別 ID を挟む A,B,A も A,B になる。
- AC-2: 本文が同じでも別 ID の A,B は A,B になる。
- AC-3: 同じプロセスで A を別々の呼び出しに渡すと、各回 A が届き、合計 A,A になる（バッチ間では重複排除しない）。
PBI
```

`pwd` が示す場所が今回のプロジェクトルートです。次のどちらか一方を選びます。

## 2A. Claude Code で計画する

別のプロジェクトで `--scope local` を指定した場合、練習用リポジトリには引き継がれません。ここで `claude plugin list` を確認し、別のプロジェクトの項目が disabled と表示されることがあります。練習先にまだ導入していなければ、登録済みの Marketplace から `claude plugin install plangate@plangate --scope local` を実行します。再度一覧で有効化を確認してください。

同じ場所で `claude` を起動し、Claude Code の入力欄に以下を貼ります。

```text
/plangate:ai-dev-plan PlanGate の ai-dev-plan を使い docs/working/TASK-0001/pbi-input.md から同じディレクトリに plan.md、todo.md、test-cases.md を作成してください。計画だけで止め、承認・実装はしないでください。
```

書き込みの確認が出たら、上記 3 ファイルが練習用リポジトリの中にあるかを確認します。コマンドが見つからない場合は `/plugin` で PlanGate の有効化と名前を確認して再起動します。

## 2B. Codex で計画する

同じ場所で `codex` を起動し、Codex の入力欄で以下を依頼します。

```text
PlanGate の ai-dev-plan を使い docs/working/TASK-0001/pbi-input.md から同じディレクトリに plan.md、todo.md、test-cases.md を作成してください。計画だけで止め、承認・実装はしないでください。
```

スキルを認識しない場合はターミナルで `codex plugin list` を実行します。Marketplace 登録だけで止まっていれば `codex plugin add plangate@plangate` を実行し、有効化を確認してから新しいセッションで再開します。

## 3. 何ができたか確認する

どちらのツールでも、終了後に同じプロジェクトルートで確認します。

```sh
for file in plan.md todo.md test-cases.md; do
  test -s "docs/working/TASK-0001/$file" && echo "OK $file" || echo "要確認 $file"
done
git status --short -uall
```

3 件の OK が出たら経過時間を記録します。次は中身を読みます。

- `plan.md` に、どの ID を記録し、いつ重複と判断するかが書かれていますか。
- `todo.md` には、修正前の再現から修正後の検証までの順序がありますか。
- `test-cases.md` は、同じ ID を 2 回渡すケースと異なる ID を渡すケースの両方を検証しますか。別の呼び出しに同じ ID を渡した場合も各回に通知されますか。

ファイルが足りない場合は `pwd` と入力ファイルの場所、書き込み許可を確認します。質問で止まった場合は例題の範囲を回答し、既存の生成物を確認してから不足分だけを依頼します。実装差分があれば承認に進まず、原因を確認します。

## 4. 人間が計画を確認する

[Phase 0](../../staged-adoption-guide.md) は計画やゲートを省略できる体験です。今回はその先の計画作成を試しました。プラグイン単体には操作を強制的に止める Hook は含まれません。

承認を必須にする運用（guarded flow）では、先に対象リポジトリの Hook 配線と停止動作を確認します。計画レビュー（C-1、C-2）を経て、人間が範囲とテストに納得した時点で **Human C-3** として明示的に計画を承認します。承認記録と対象計画の一致を確認して初めて実装に進みます。今回の練習は承認前で終了です。

[導入経路別の保護範囲](../reference/hook-coverage.md) で、未承認の編集を止められるか、どの動作が未確認かを確認してください。

次に [Codex のガード付き実行](./codex-guarded-execution.md) で、実装を開始する条件を確認できます。

今回の練習用にだけ Claude Code のローカル導入を追加した場合は、終了後に同じ場所で `claude plugin uninstall plangate@plangate --scope local --keep-data` を実行し、一覧を確認します。
