# TASK-1636 installer 所有権の保護

対象は Claude 直接展開と撤去。基準 main は `0d8d9468b815ed7068b31b1a5742667d745ad202`。Codex の撤去は対象外。

新規作成した通常ファイルごとに SHA-256、device、inode、ctime、mode を v2 manifest に記録する。再導入では記録を維持し、存在しないことを観測した記録を失効する。撤去と `--force` 更新は記録が一致するファイルだけを対象とする。削除前に記録を失効し、ファイル書込・記録更新の途中で中断した場合は残存ファイルを保護する。未所有・変更済みファイル、リンク、旧 manifest は保持する。旧 manifest は引き継がないため、旧バージョンの installer でアンインストールしないこと。

target は `realpath` で解決してから扱う（2026-12 の是正。PR #1639 の敵対レビュー major-1）。target の祖先や target 自身が symlink でも導入でき、manifest のキーは解決後の root からの相対パスなので、表記（symlink 経由・実パス・相対・`..`・末尾スラッシュ）が違っても同じ記録を使う。解決できない symlink（dangling・循環）を含む target は、リンク先に何も作らずに rc=1 で止める。解決後の root より下では、従来どおりすべての成分の symlink を拒否する。v1 manifest だけがある導入先では、`--force` の導入と撤去を rc=1 で止め、移行手順（`docs/plangate-plugin-migration.md` の「Migrating from a v1 manifest」）を案内する（major-2）。ctime や inode が変わるコピー・復元、メタデータ変更でも削除対象外となる。所有記録を失ったファイルは手動確認が必要。

### 残存脅威モデル

| 守るもの | 守らないもの |
| --- | --- |
| 解決後の root より下の symlink（親ディレクトリ・配布ファイル位置・manifest）を経由する書き込みと削除 | symlink の target が指す先（利用者が指定した場所として受け入れる。意図せず作られた symlink を target にすると、その先へ導入される） |
| 未所有のファイルと、記録後に内容・inode・ctime・mode が変わったファイルの上書きと削除 | 判定から書き込み・unlink までの間の差し替え（悪意ある並行プロセスに対する TOCTOU 防御は提供しない） |
| v1 manifest を根拠にした削除と上書き | 旧 manifest のある環境での旧 installer の使用（従来の危険が残る） |

この検査は多層防御の 1 層であり、完全性は主張しない。保証の主体は C-4 の Human レビューと、利用者のバックアップである。同じ内容は `install.sh` の `_claude_files` の冒頭コメントにも書いている。

## 検証とレビュー

独立担当が fixture と実装をレビュー。基準 installer は13件中3成功・4失敗・6エラー。修正後、17件成功。`sh -n install.sh`、`python3 -m py_compile tests/test_installer_ownership.py`、standalone の extras wrapper が成功。部分 snapshot のため全体 `tests/run-tests.sh` はローカル未実施。

| 観点 | 検証と対応 |
| --- | --- |
| 1 要件 | 既存、新規、再導入、編集、旧 manifest、dry-run を隔離 fixture で確認。旧記録の自動所有化はしない。 |
| 2 動作 | 独立レビューで欠損記録の再利用による誤削除を検出。欠損観測時に失効し、再作成テストで確認。 |
| 3 設計 | 同一内容の置換を識別するため inode 等を追加し、親リンク・変更済み・force を保護。並行変更は上記制約。 |
| 4 回帰 | テストを既存 extras 契約に接続、単独実行は成功。GitHub CI と全体 suite は PR の exact HEAD で確認が必要。 |
| 5 完了 | 最終差分・CI・必須レビューと Human C-4 は未確認。Draft とし、マージしない。 |

独立レビューの指摘: stale receipt、同内容の別 inode、Python 3.8/3.9 の `Path.stat` 互換性、旧版アンインストール、target のリンク祖先、並行変更。前3件は修正と fixture を実施し、後3件は上記制約として記録。実機導入、全OS・全ファイルシステム、並行変更は未検証。

## 敵対レビューの回避クラス台帳（追記専用、`review-principles.md` §7-quater）

| クラス | 代表例（最小再現） | 検出ラウンド | 是正 | 前ラウンドが見つけられなかった理由 |
| --- | --- | --- | --- | --- |
| `..` の物理解決と shell の論理解決の食い違い | `ln -s real/a la` のあと `--target la/../x` → `real/x` に導入 | R1（`6ef6de63`） | 是正なし。Q 決定の `realpath` 正規化どおりで、導入先は外ではなく解決先として案内に表示される。V2 候補 | 初回の敵対レビュー（PR #1639）は symlink 祖先の有無を見ており、`..` と symlink の組み合わせの解決順を対象にしていなかった |
| OSError が整形されず traceback で終わる | target を `chmod 500` で導入 → rc=1、`PermissionError` の traceback、`summary:` なし | R1 | 是正なし。rc=1 で書き込みはなく、成功に見せかけない。整形は V2 候補 | 初回は rc と書き込みの有無を判定軸にしており、失敗時の表示形式を観点に持っていなかった |
| 撤去の結果件数が出ない | 導入後に `agents/` を symlink にして撤去 → 全件 retained で rc=0、件数表示なし | R1 | 是正なし（info）。外は消えず失敗の隠蔽ではない。V2 候補 | 件数表示（T-10）の対象を導入に限っていた |

| dry-run が失敗する本実行を成功と報告する | `: > reg; sh install.sh --claude --dry-run --target reg` → `WOULD COPY` と rc=0。本実行は `NotADirectoryError` で rc=1（FIFO・ソケット・`/dev/null`・ファイルを指す symlink・祖先が非ディレクトリでも同じ） | R2（`6ef6de63`） | 未定（Human 判断待ち） | R1 は本実行の rc と書き込みだけを見ており、dry-run と本実行の判定の一致を観点に持っていなかった。事前検査は dangling だけを止め、非ディレクトリを対象にしていない |
| ASCII stdout で印字コマンドが壊れる | `mkdir "nb é"; env PYTHONIOENCODING=ascii sh install.sh --claude --target "nb é"` → `'.../nb \xe9'` を印字。貼り付けると存在しない場所を指す（撤去は rc=1 で安全側） | R2 | 未定（Human 判断待ち） | `backslashreplace`（H-10 の是正）が新たに作った穴。R1 は別 cwd と空白・`'` の引用だけを試し、非 ASCII と出力エンコーディングの組み合わせを見ていなかった |

R2 の収束判定: 所有検査（dangling の停止・realpath 正規化・v1 ガード・撤去）を回避する新クラスはなし。ただし R1 と R2 の両方で表示・出力層の新クラスが出たため、`todo.md` T-15 の停止条件（2 ラウンド連続で新クラス）に該当し停止した。Human が 2026-12-15 に「台帳に記録して収束扱い」と判断し、R2-01 / R2-02 はコードを直さず V2 候補とした（上表の「未定」はこの判断で確定）。

打ち切りにあたり完全性は主張しない。本検査は多層防御の 1 層で、守る範囲は冒頭の残存脅威モデルのとおり。保証の主体は C-4 Human レビューと利用者のバックアップである。

### V-3（Codex 独立レビュー、`2cb60998`、2026-12-15）

| # | severity | 内容 | 差分内か | 対応 |
| --- | --- | --- | --- | --- |
| 1 | major | 移行手順 3 がバイト一致だけで削除を許す。導入前に同じ内容を置いた利用者ファイルや、親 symlink の先のファイルに及ぶ | 内 | 是正: 削除前に来歴と親 symlink を確かめる条件を追記 |
| 2 | major | v2 の保護の説明が `--codex` にも及ぶように読める（Codex 側は `rm -rf` で同期） | 内（文書） | 是正: 保護は `--claude` に限ると明記 |
| 3 | major | 撤去で unlink に失敗すると所有記録だけ消え、再実行は rc=0 | 外（`e683fd4d` と同じコード、意図的な順序） | 別 Issue 候補 |
| 4 | major | 配布元が欠けていても `copied=0` で rc=0 | 外（同上） | 別 Issue 候補 |
| 5 | minor | 比較コマンドのパイプで `git show` の失敗が一致に見えうる | 内 | 是正: 一時ファイルに書いてから `&&` で `cmp` |
| 6 | minor | TC-14 が再導入後の内容と v2 記録を確かめていない | 内 | 是正: 一致ファイルの内容と v2 のキーを検証 |
| 7 | minor | `.claude/` だけの自動検出で rc=1 | 外（同上） | 別 Issue 候補 |

#3・#4・#7 は新しい回避クラスだが、本 PR が変えていない経路であり、PR #1639 の範囲外として記録する。2026-12-15 に起票: #3 → #1705、#4 → #1707、#7 → #1709。

R1 の範囲外（本差分にないコード）: `--version` が v1 manifest だけの環境で `Installed: v<version>` と表示する。v1 を所有の根拠にしない方針と食い違うため、別 Issue 候補として扱う。

R1 で塞がっていた経路: dangling symlink の target、manifest の symlink、配布ファイルと `agents/` の symlink 置換後の撤去、FIFO と `--force`、編集・hard link されたファイル、v1 + `--force`（auto モード含む）、manifest なしの撤去、`--dry-run --uninstall`、別 cwd からの印字コマンド。
