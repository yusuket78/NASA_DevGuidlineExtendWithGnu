# ソフトウェア保証・安全の拡張指針

NASA-STD-8739.8Bを基準に、GNU Coding Standardsの実装・文書化・配布に関する指針を組み合わせた日本語の**非公式草案 0.1**です。NASAの原要求を維持し、GNU由来の追加案には `EXT-001` ～ `EXT-051` を付けています。

**[原典収録版PDFを開く](output/extended.pdf)** ・ [日本語本文を読む](output/extended.md) ・ [分類を確認する](review/index.html) ・ [検証結果を見る](output/verification.md)

## 目的別の読み方

| 目的 | 最初に開くファイル | 確認する内容 |
|---|---|---|
| 適用する条項を選ぶ | [拡張指針 PDF](output/extended.pdf) | pp.3–4でNASAの適用条件、pp.5–19で本編45条、p.20で独立検証と適用調整、pp.21–22でGNU固有の6条を確認する |
| NASAの要求から追加案を探す | [NASA表1の逆引き](output/nasa_index.csv) | SWE番号から比較対象の拡張IDを探す |
| 追加案の根拠を調べる | [条項台帳](output/clauses.csv) | 適用条件、本文、確認例、原典ページ、GNUの判定IDを確認する |
| GNUの各記述がどう扱われたか調べる | [変更点一覧](output/changes.csv) | 原文、分類、処置理由、拡張IDを確認する。参考・保留の行も含む |
| 未確定の判断を確認する | [保留事項](review/issues.md) | PDF p.23と併せて、保留の理由と判断に必要な情報を確認する |

PDFの冒頭24ページが日本語の草案です。巻末にはNASA原典全65ページとGNU原典全89ページを収録しています。本文中の `N` と `G` は各原典PDFの先頭を1とするページ番号です。収録版では **Nの番号に24、Gの番号に89を加える**と該当ページを開けます。

## 承認範囲と残件

2026年12月28日に、GNUの記述を分割した1,681件の**分類案**を一括承認しました。各追加条項の採用と確認例の妥当性は未承認です。個別案件で使用する際は、NASA表1の適用行と保証作業を確認し、対象に合う追加案を選んでください。

| 分類 | 件数 | 草案での扱い |
|---|---:|---|
| C 部分一致 | 72 | 共通部分を踏まえ、具体的な条件や方法を補足 |
| D 対応する具体的指定を未確認 | 869 | 対象場面を限定して追加を提案 |
| F 説明・例・一覧 | 735 | 原典に参考情報として保持 |
| U 判断保留 | 5 | 異常時の制御4件と配布権限1件を適用対象から除外 |

C・Dの計941件を本編842件とGNU固有付録99件に振り分け、関連する記述を51条に集約しました。A（既充足）、B（変換後同等）、E（競合）は一次判定で各0件です。自動分割や検索には見落としの可能性があり、原文の細目や例外の確認が必要です。[判定基準](review/rules.md)と[判定例](review/pilot.md)に判断方法を記載しています。

## 根拠をたどる例

1. [条項台帳](output/clauses.csv)で `EXT-005`「呼出し失敗とメモリの寿命」を探します。
2. [変更点一覧](output/changes.csv)を同じ拡張IDで絞ります。`G0073.01` は呼出しの失敗検査、`G0073.02` は診断に含める情報です。
3. [レビュー画面](review/index.html)で各IDを検索し、GNU p.11とNASA pp.27–28のSWE-134を照合します。収録版PDFではそれぞれp.100とpp.51–52です。
4. 失敗後の終了や復帰は `G0076.01` と `G0076.02` の保留理由を確認します。失敗を検出する指示と、検出後にどの状態へ移るかを分けて判断しています。

CSVはUTF-8です。表計算ソフトでは、SWE番号の先頭ゼロや原文中のコードを保持するため、列を文字列として読み込んでください。

## レビューの記録

[レビュー画面](review/index.html)をローカルのブラウザで開きます。分類案に同意する場合は「承認（YES）」、見直しが必要な場合は「否認（NO）」を選びます。再確認する場合は「すべて」または「承認済み」を選んでください。

- [一次判定](review/decisions.csv)は分類時点の記録です。承認結果は[一括承認記録](review/reviews.csv)と[復元用JSON](review/approved.json)に保存しています。
- 画面での変更はブラウザ内に保存されます。集計用CSVと再開用JSONは画面からダウンロードできます。ブラウザの保存が使えない場合は閉じる前にJSONを保存してください。
- 画面での変更はプロジェクトのCSVや草案へ自動反映されません。分類を変更した場合は、承認記録・[統合入力](output/integration_queue.csv)・[条項定義](tools/clauses.txt)の対応を確認してから再生成してください。現在の統合処理は全件承認済みのIDと順序を検査します。

## 原典と作業記録

判断根拠は次の2つのローカルPDFに限定しました。インターネットや原典が参照する外部文書からの補完は行っていません。分類・要約・執筆にはCodexの言語能力を使用しています。

- [NASA-STD-8739.8B](input/NASA-STD-87398-RevisionB.pdf) — 2022年9月8日承認。適用範囲は§1、要求と保証作業は§4.3・表1を参照してください。
- [GNU Coding Standards](input/GNU_Coding_Standards.pdf) — 2026年4月27日更新。利用条件はPDF p.2、GNU Free Documentation License本文と追補はpp.80–87にあります。

| 場所 | 内容 |
|---|---|
| [PLAN.md](PLAN.md) | 作業計画、分類方針、検収条件 |
| [work/](work/) | [原文ページ一覧](work/pages.csv)、[GNU台帳](work/gnu.csv)、[NASA台帳](work/nasa.csv)、照合用画像と抽出テキスト |
| [review/](review/) | [対応表](review/links.csv)、[検索記録](review/search.csv)、[逆方向の候補](review/reverse_candidates.csv)、レビュー画面と承認記録 |
| [output/](output/) | 草案、条項台帳、変更点一覧、検証報告 |
| [tools/](tools/) | 抽出・分類・統合・PDF生成・検証・資源集計のスクリプト |
| [records/](records/) | [入力ハッシュ](records/inputs.sha256)、[工程別の資源消費](records/usage.csv)、セッション集計JSON |

資源記録はターンごとの経過秒、トークン数、メッセージ数、ツール呼出し数を示します。キャッシュ入力は入力の内数です。`snapshot` は集計時点の暫定値、`aborted` は中断、空欄は未取得を表します。

## 草案の再生成と検証

閲覧だけなら再生成は不要です。再生成にはmacOS、Python 3、Swift、PDFKit、AppKit、ヒラギノ角ゴシックとMenloを使用します。以下は固定した原典と既存の台帳を使う手順です。出力を上書きするため、編集内容を残す場合はプロジェクトのコピーで実行してください。

プロジェクト直下で次のコマンドを順に実行します。入力ハッシュが一致しない場合は原典の版を確認してください。

```sh
shasum -a 256 -c records/inputs.sha256
python3 tools/integrate.py
swift -module-cache-path "$PWD/work/swift-cache" tools/render.swift
python3 tools/merge.py
swift -module-cache-path "$PWD/work/swift-cache" tools/verify.swift
```

- 日本語条項の編集元は [tools/clauses.txt](tools/clauses.txt) です。導入文や保留事項は [tools/integrate.py](tools/integrate.py) にあります。生成後のMarkdownを直接編集してもPDFには反映されません。
- 現行版の検査結果は `pages 178 bookmarks 30` です。`diff`、`size`、`pixels`、`check` が出た場合は、抽出文字、ページ寸法、画像、草案の記載をそれぞれ確認します。詳しくは[検証報告](output/verification.md)を参照してください。
- 原典の再抽出やレビュー画面の再構築については[判定基準の再生成手順](review/rules.md#再生成)を参照してください。原典の版や抽出順が変わるとIDの対応も変わり得ます。
