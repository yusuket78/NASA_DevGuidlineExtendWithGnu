from pathlib import Path
from collections import Counter,defaultdict
import json,csv,re,hashlib
o=Path('output')
def rows(path):
 with open(path,encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
def save(path,h,rs):
 with (o/path).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(rs)
for line in Path('records/inputs.sha256').read_text().splitlines():
 digest,path=line.split()
 assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest
queue=rows(o/'integration_queue.csv')
assert len(queue)==len(set(r[0] for r in queue))==1681
assert [r[0] for r in rows('review/reviews.csv') if r[3]=='承認']==[r[0] for r in queue]
N={r[0]:r for r in rows('work/nasa.csv')}
clauses=[];mapping={};pairs=defaultdict(list)
for line in Path('tools/clauses.txt').read_text().splitlines():
 if line.startswith('# '):section=line[2:];continue
 rg,title,cond,rule,check=line.split('|')
 key='EXT-%03d'%(len(clauses)+1)
 clauses.append([section,key,title,cond,rule,check])
 for part in rg.split(','):
  nums=list(map(int,part.split('-')))
  for num in range(nums[0],nums[-1]+1):
   assert num not in mapping
   mapping[num]=key
changes=[];holds=[]
for row in queue:
 id,g,s,p,k,label,t,keys=row[:8]
 if k=='F':ext='';action='参考';reason='説明・例示・既存の一覧として原典に残す。独立条項は設けない。'
 elif k=='U':ext='';action='保留';reason=row[8];holds.append(row)
 else:
  assert k in ['C','D']
  ext=mapping[int(g[1:])];pairs[ext].append(row)
  action='GNU固有付録案' if int(ext[-3:])>45 else '条件付き追加案'
  reason=('共通事項はNASA原文に残し、具体的な条件・方法を補足。' if k=='C' else 'NASAに同じ具体的指定を確認できず、対象場面に限り補足。')+'段落内の例・背景は解釈資料。'
 changes.append([id,k,s,p,keys,ext,action,reason,label,t,row[8],row[10],row[12]])
print(Counter(x[6] for x in changes))
assert len(holds)==5 and len(pairs)==len(clauses)==51
save('changes.csv','GNU_ID 分類 GNU節 GNU_PDF頁 NASA候補ID 拡張ID 草案処置 処置理由 原論点 原文 比較理由 当初編集案 分類承認',changes)
def ranges(vals):
 out=[]
 for x in sorted(set(map(int,vals))):
  if out and x==out[-1][1]+1:out[-1][1]=x
  else:out.append([x,x])
 return ', '.join(str(a) if a==b else f'{a}–{b}' for a,b in out)
pages=[]
def page(name,unit,*cards):pages.append(dict(name=name,unit=unit,cards=cards))
def card(title,body,meta='',check='',ref=''):return dict(title=title,body=body,meta=meta,check=check,ref=ref)
page('ソフトウェア保証・安全の拡張指針','非公式草案  /  0.1',
card('この文書の使い方','適用するNASA要求を特定し、該当する作業の追加案を選ぶ。各条の確認例から、レビューや試験で確かめる内容を決める。原要求と保証作業は巻末原典の表1で区別する。','NASA-STD-8739.8B    ×    GNU Coding Standards'),
card('適用の境界','本編45条と付録Bの6条は編集上の提案であり、NASAによる承認や規格の改訂を意味しない。全件一括承認の対象は比較分類。個々の追加条項と確認例は未承認である。','適用判断者向け','保留5件は適用対象から除外。個別案件の安全判定には使用しない。'),
card('基準版と参照方法','NASAは2022年9月8日承認版、GNUは2026年4月27日更新版。NとGの頁番号はそれぞれ原典PDFの先頭を1とする。EXT番号は本書の追加案、SWE番号はNASA表1の行を示す。','原典2点を巻末に収録','個別の英文と処置は changes.csv、条項別の出典は clauses.csv に収録。'))
page('対象と適用の決め方','NASA  /  §1–3',
card('1　適用する作業を特定する','NASAのために作成・取得・提供・保守するソフトウェアを対象とする。契約等で適用される範囲を確認する。保証と安全に関する記録を維持する。文書の様式は案件に応じて決める。','NASA §1.1–1.4 の要旨  /  N5–6','追加案の対象を製品、構成要素、開発用ツールごとに区別する。'),
card('2　原要求を優先する','本書によって既存の要求を免除しない。要求文書間の競合はNASA §2.3の権限と手続に従う。参照先だけにある規定の内容は補完していない。','NASA §2.1–2.3 の要旨  /  N6–8','適用判断に未提供の規格が必要な場合は、推測で解決せず未確認と記録する。'),
card('3　規範の強さを読み分ける','NASA原文の shall は要求、should は推奨、may は許可を表す。用語はNASA §3に従う。追加案はすべて条件付きの推奨。GNUの義務・禁止・例外を含む正確な表現は原典と照合する。','NASA §1.1、§3  /  N5、9–14','追加案の採用だけでNASA又はGNUへの全面的な適合を表明しない。'))
page('保証・安全と表1の使い方','NASA  /  §4.1–4.3',
card('4.1　保証の役割','規定どおりに開発・維持され、意図した動作を行い、意図しない動作を防いでいるかを評価する。管理側は必要な技能と資源を用意し、保証活動からの情報に対処する。','NASAの要旨  /  N15','選んだ追加案と実装、その確認結果を対応付ける。'),
card('4.2　安全上重要な機能の判定','ハザードへの寄与、制御・軽減、安全上重要な機能の制御、損害の軽減、危険な状態の検出・報告・是正を調べる。該当性はハザード分析へ追跡できるようにする。','NASAの要旨  /  N15–16','一般的なエラー処理を採用しても、安全状態への移行の評価を省略しない。'),
card('4.3　適用行と保証作業を対にする','SASS-01に従い、責任を持つプロジェクト管理者は、構成要素に適用される要求について表1の保証・安全活動を行う。各EXTのNASA参照は比較先であり、適用行を決定するものではない。','NASAの要旨  /  N16–47','例としてSWE-061では選定した規約とコードを対照する。EXT-019の書式を選んだ場合も、他の規約項目を確認する。'))
index=[];refs=[]
for i,(section,key,title,cond,rule,check) in enumerate(clauses):
 rr=pairs[key];ks=sorted(set(k for r in rr for k in r[7].split(',') if k))
 ns=ranges(p for k in ks for p in N[k][2].split(','))
 gs=ranges(p for r in rr for p in r[3].split(','))
 ss=list(dict.fromkeys(r[2] for r in rr))
 ref='N '+ns+'   /   G '+gs+'   /   GNU §'+', '.join(ss)
 meta=key+'    '+('GNU限定' if i>=45 else '推奨案')+'    '+cond
 index.append([key,section,title,cond,rule,check,','.join(ks),ns,gs,' '.join(r[0] for r in rr)])
 if i%3==0:cards=[]
 cards.append(card(title,rule,meta,check,ref+'   /   '+', '.join(('SWE-'+k if len(k)==3 else k) for k in ks)))
 if i%3==2:page(section,'追加案  /  '+('付録B' if i>=45 else '§4.3'),*cards)
save('clauses.csv','拡張ID 章 見出し 条件 追加案 確認例 NASA候補ID NASA頁 GNU頁 GNU_ID',index)
for k in N:
 if re.fullmatch(r'\d{3}[a-d]?',k):
  refs.append([k,N[k][1],N[k][2],', '.join(x[0] for x in index if k in x[6].split(',')) or '原要求を維持'])
assert len(refs)==103
save('nasa_index.csv','SWE NPR節 NASA頁 比較先の追加案',refs)
page('独立検証と適用調整','NASA  /  §4.4–4.5・付録A',
card('4.4　独立検証及び妥当性確認','技術面、管理面、財務面の独立性を維持する。IV&Vの対象と分析の厳密さはリスクに応じて決める。提供者が行う検証と、開発者が行う実装の責任を区別する。','NASAの要旨  /  N48–56','§4.4.2.29、32、33ではインタフェース、コード規約、セキュリティリスクの検証対象を確認する。'),
card('4.5　テーラリング','NASAの要求を調整するときは所定の審査と同意を得る。適用対象なのに完全には実施しない要求にはリスクと理由を記録する。分類変更に伴う計画や契約への影響を確認する。','NASAの要旨  /  N56–57','追加案を選ばない場合と、既存要求の適用を変更する場合を区別する。'),
card('付録A　ハザード分析','ソフトウェアがハザードを引き起こす場合と制御する場合の両方を扱う。冗長系で同じソフトウェアを使う場合の共通原因にも注意する。表2は原因を検討するための資料として扱う。','NASAの要旨  /  N58–65','入力、メモリ、例外処理の変更について、関連するハザードと制御への影響をたどる。'))
pages.insert(18,pages.pop())
page('保留事項と判断に必要な情報','適用対象外  /  5 件',
card('確保失敗時の制御','非対話時の致命的エラー、対話時のコマンド中断と受付への復帰、複雑な構造の確保失敗時の致命的エラーを一律には採用しない。','G0076.01・02、G0563.01  /  SWE-134  /  N27–28','各状態から安全状態へ移れるか、制限時間内に応答できるかを対象機能ごとに確認する。'),
card('想定外の状態での即時中止','到達しないはずの状態を検出したときの abort は保留する。理由の記録はEXT-020で扱う。','G0082.01  /  SWE-134  /  N27–28','中止後の機器・制御対象の状態、回復経路、許容時間が必要。'),
card('配布物の読取りと探索','すべての利用者にファイルの読取りとディレクトリの探索を許す設定は保留する。書込み権限を扱うEXT-045とは別に判断する。','G1000.01  /  SWE-085・157  /  N32、43','配布先、アクセスを許可された主体、通信機能の有無を特定する。'))
page('原典・編集履歴','出典  /  利用条件',
card('NASA-STD-8739.8B','Software Assurance and Software Safety Standard. National Aeronautics and Space Administration. Approved 2022-09-08. NASA原文の全65頁を原順で収録。','原典 N  /  65 頁'),
card('GNU Coding Standards','Richard Stallman, et al.  Last updated April 27, 2026.  Copyright © 1992–2021, 2024, 2025, 2026 Free Software Foundation, Inc. GNU Free Documentation License, Version 1.3 or any later version. No Invariant Sections, Front-Cover Texts or Back-Cover Texts.','原典 G  /  89 頁','原文の利用条件はG2、GNU Free Documentation License 全文と追補はG80–87に収録。'),
card('編集記録','2026-12-28　日本語草案 0.1。原典の英語本文を保持し、比較台帳から日本語の要約、追加案及び確認例を作成。確認例は編集上の提案。外部配布は本作業の対象外。','内部検討用  /  原典の公式改訂ではない','原典間のページ番号は独立。巻末ではNASA、GNUの順に参照できる。'))
toc=[f'{i+2:02}  {p["name"]}' for i,p in enumerate(pages)]
toc+=['25  原典 N　NASA-STD-8739.8B','90  原典 G　GNU Coding Standards']
pages.insert(0,dict(name='ソフトウェア保証・安全の拡張指針',unit='目次',cards=[],toc=toc))
assert len(pages)==24
md=['# '+pages[0]['name'],'**非公式草案 0.1　｜　2026-12-28　｜　内部検討用**','[原典 N](../input/NASA-STD-87398-RevisionB.pdf)　[原典 G](../input/GNU_Coding_Standards.pdf)　[条項別出典](clauses.csv)　[変更点一覧](changes.csv)　[NASA表1からの逆引き](nasa_index.csv)','[原典収録版PDF](extended.pdf) の目次から各章を参照できる。']
for pg in pages[1:]:
 md+=['## '+pg['name'],pg['unit']]
 for a in pg['cards']:
  md+=['### '+a['title'],'**'+a['meta']+'**',a['body']]
  if a['check']:md+=[('確認例（編集提案）　' if a['meta'].startswith('EXT-') else '')+a['check']]
  if a['ref']:md+=['出典　'+a['ref']]
(o/'extended.md').write_text('\n\n'.join(md)+'\n')
(Path('work/layout.json')).write_text(json.dumps(pages,ensure_ascii=False))
print(max((len(c['ref']),c['ref']) for p in pages for c in p['cards']))
