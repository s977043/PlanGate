# test.yml の 2 shard 化（HO パス・Human 適用）

`.github/workflows/test.yml` は Hardening Override 対象のため AI は編集しない。差分案は同じディレクトリの `test-yml-matrix.patch`。

## 前提

- runner 側の改修（`tests/run-tests.sh` の `PG_EXTRAS_INCLUDE` / `PG_EXTRAS_EXCLUDE`）が main に入っていること。順序が逆だと env が無視され、両 job が全件を回して timeout が再発する（plan RK-8）

## 手順

1. main を最新にした作業ツリーで差分が当たることを確かめる

   ```sh
   git apply --check docs/working/TASK-1684/evidence/test-yml-matrix.patch
   ```

2. 適用して commit し、PR を出す

   ```sh
   git apply docs/working/TASK-1684/evidence/test-yml-matrix.patch
   git diff -- .github/workflows/test.yml
   ```

3. PR の Test workflow で次を確認する（TC-H1 / AC-5）
   - job が `plangate CLI tests (main)` と `plangate CLI tests (ta-61)` の 2 つになる
   - 両 job のログに `[extras] selection:` 行がある（`main` は `… → N-1 of N files`、`ta-61` は `1 of N files`）
   - 両 job の `[base] pass=… fail=…` 行が一致し、`Results:` の pass が `pass(main) + pass(ta-61) − pass(base) = pass(全件)` を満たす（AC-3）
   - 2 job の所要と遅い方が 10 分未満

## 影響

- job 名が変わる。必須チェックは `Markdown lint` のみ（H-1 で Human 確認済み）
- `timeout-minutes: 10` は据え置き
