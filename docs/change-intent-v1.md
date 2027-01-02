# 変更意図 v1（#1772、Shadow）

既存の計画・リスク評価を補う任意の JSON。1件の観測対象ごとに照合する。
信頼済み計画ストアから取得した記録のみを使い、PR内の申告を採用しない。
照合側が独立に固定した planId、revision、base（小文字40桁SHA）と完全一致させる。
既存の承認、着手判定、再承認には使わない。

```json
{
  "version": 1,
  "planId": "demo",
  "revision": 1,
  "base": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "kind": "dependency",
  "exhaustive": true,
  "items": [
    {"id":"A->B","op":"add","reason":"会員照会","ref":"plan#2"}
  ]
}
```

revision は正の安全整数。文字列は前後空白なし・空不可。kind は domain
（規則ID）、dependency（有向辺）、contract（メソッドとパス）。
op は add/update/remove。IDは同じkind内で一意、大小文字を区別。
exhaustive はそのkind全体を列挙したかを表す真偽値。
同一ID・操作は aligned。異なる操作または完全列挙外は divergent。
例の A->C 追加は divergent、部分列挙なら unknown。
欠落・不正・旧版・曖昧な記録は unknown。差分なしは none。
P0 は正規化済み入力のみ。実ストア連携・実差分抽出は対象外。

観測入力は kind/id/op と真偽値 complete/changed。IDの正規化は呼出側で行う。
complete=true かつ対象・計画・固定値がすべて有効な場合のみ、
changed=false は none、true は照合。それ以外は unknown を優先する。
