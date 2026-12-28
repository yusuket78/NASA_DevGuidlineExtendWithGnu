# 工程4の保留事項と集計

工程4終了時点の記録。工程5の承認状況は [承認記録](reviews.csv) を参照。GNU本文 998 ブロックから 1681 判定単位。NASA表1 103 行、保証作業の分割候補 198 件。対応リンク 1430 件。

A 0　B 0　C 72　D 869　E 0　F 735　U 5

## 保留

### G0076.01　GNU PDF p.11

If malloc fails in a noninteractive program, make that a fatal error.

安全又はミッション上重要なソフトウェアの初期化・安全状態への終了・メモリ変更検出・入出力検査・例外処理等を求める。個別のAPIや診断書式は特定しない。「失敗時の終了・対話ループ復帰」で安全状態を保証できるかは対象機能と終了時の状態に依存する（c・j・k・l）。

### G0076.02　GNU PDF p.11

In an interactive program (one that reads commands from the user), it is better to abort the command and return to the command reader loop.

安全又はミッション上重要なソフトウェアの初期化・安全状態への終了・メモリ変更検出・入出力検査・例外処理等を求める。個別のAPIや診断書式は特定しない。「失敗時の終了・対話ループ復帰」で安全状態を保証できるかは対象機能と終了時の状態に依存する（c・j・k・l）。

### G0082.01　GNU PDF p.12

In error checks that detect “impossible” conditions, just abort.

安全又はミッション上重要なソフトウェアの初期化・安全状態への終了・メモリ変更検出・入出力検査・例外処理等を求める。個別のAPIや診断書式は特定しない。「即時中止」で安全状態を保証できるかは対象機能と終了時の状態に依存する（c・j・k・l）。

### G0563.01　GNU PDF p.36

If your program creates complicated data structures, just make them in memory and give a fatal error if malloc returns NULL.

安全又はミッション上重要なソフトウェアの初期化・安全状態への終了・メモリ変更検出・入出力検査・例外処理等を求める。個別のAPIや診断書式は特定しない。「致命的エラー」で安全状態を保証できるかは対象機能と終了時の状態に依存する（c・j・k・l）。

### G1000.01　GNU PDF p.77

Make sure that all the files in the distribution are world-readable, and that directories are world-readable and world-searchable (octal mode 755).

納入物の保管・取扱い・納入・リリース・保守手順を確立し実施する。異なる構築ツールや配布形式でも手順を設けられる。配布対象・閲覧を許可された範囲と通信機能の有無が必要。ローカルな読取許可と不正アクセスを同一視しない。

## 工程5で優先して確認する点

- Uの判定を解消するには適用先と終了時の状態又は配布対象が必要。原典外の事実を補わず、不明なら保留を維持する。
- Cは手段と目的の混同、Dは類義表現の見逃し、Fは例中の指示の見逃しに注意。GNU §4.10の一覧は §4.8 の命名指示と併読する。§5.1の書式推奨の扱いはG0575を併読する。
- GNU §6.8の箇条書きはG0741、§7.3のREADME項目はG0993の条件を引き継ぐ。表・リスト・コードの空白、字下げ、頁またぎは原画像を優先する。NASA表1のSWE-052内のクラス対応はPDF p.33で確認する。
- 154頁でテキストと座標行の非空白文字の出現数を照合。両方ともPDFKit由来のため、同じ文字化け、列の誤対応や順序誤りは検出できない。全頁の目視照合は未完了。
- 自動判定を含む。複文の分割不足や説明文の過分割、同じ論点内での判定理由の共用があり得る。件数は要求事項の確定数ではない。
