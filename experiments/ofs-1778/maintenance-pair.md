# 保守変更のペア比較（Shadow）

Allow a nonzero major vN or vN.M where minor is zero or positive with no leading zeros. Reject non ASCII digits.

独立した一時セッションで同一ソースと変更依頼から置換差分を生成。Bのみ次の影響メモを追加。

project version regex; preserve fullmatch and non-string guard.

## A

変更ファイル1、差分ハンク 1。入力 14873（キャッシュ 11776）、出力 45、生成 7.692 秒。復旧 [36.43, 36.01, 43.27, 36.81, 36.57] ms（中央値 36.57）。

~~~diff
--- shadow.py
+++ shadow.py
@@ -14,7 +14,7 @@
     if (not isinstance(plan, dict) or set(plan) != {"source","version","approver","stages"}
             or not names([plan["source"]]) or plan["approver"] != "human"
             or not isinstance(plan["version"], str)
-            or not re.fullmatch(r"v[1-9][0-9]*", plan["version"])
+            or not re.fullmatch(r"v[1-9][0-9]*(?:\.(?:0|[1-9][0-9]*))?", plan["version"])
             or not isinstance(plan["stages"], list) or not plan["stages"]):
         raise ValueError("invalid plan")
     graph = {}
~~~

## B

変更ファイル1、差分ハンク 1。入力 14893（キャッシュ 11776）、出力 51、生成 7.649 秒。復旧 [38.12, 35.88, 36.05, 38.15, 40.54] ms（中央値 38.12）。

~~~diff
--- shadow.py
+++ shadow.py
@@ -14,7 +14,7 @@
     if (not isinstance(plan, dict) or set(plan) != {"source","version","approver","stages"}
             or not names([plan["source"]]) or plan["approver"] != "human"
             or not isinstance(plan["version"], str)
-            or not re.fullmatch(r"v[1-9][0-9]*", plan["version"])
+            or not re.fullmatch(r"v[1-9][0-9]*(?:\.(?:0|[1-9][0-9]*))?", plan["version"])
             or not isinstance(plan["stages"], list) or not plan["stages"]):
         raise ValueError("invalid plan")
     graph = {}
~~~

追加検査は元コードで失敗、両差分で成功。既存検査も成功。故障注入後に元コードを書き戻して既存検査が成功するまでを5回計測。差分再適用後も別プロセスで両検査成功。実運用の再開やモデル再生成は未検証。1ペアのみで改善・実課金・メモ作成工数は判定できず採用保留。掲載差分は一時コピーのみで適用。

追加検査

~~~python
from test_shadow import BASE,observe
for v in ['v1.0','v12.23','v1.01','v1.１','v0.2']:
 p=dict(BASE,version=v)
 assert (observe(p,p)['shadow']=='MATCH')==(v in ['v1.0','v12.23'])
~~~

既存検査

`python -B -m unittest`

対象HEAD `d4a1f94bdaeaaafac1aa05e4a40dd11823aecf62`。独立QAで置換元の一意性と境界値を再確認。生成時のツール利用履歴は未保存。最終評価資産は使用せず既存判定・承認経路には接続しない。
