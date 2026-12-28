from units import *
from collections import Counter,defaultdict
from html import escape as esc
titles.update({'4.8.1':'4.8.1 --version','4.8.2':'4.8.2 --help'})
def loc(l):return ','.join(map(str,sorted(set(x[0] for x in l))))
def ref(l):return ' '.join('%d/%d'%(p,i) for p,i,t in l)
pages=[];issues=[];positions={};alllines={};nasa={};src={};used={}
for d,count in [('G',89),('N',65)]:
 for p in range(1,count+1):
  id=d+'%03d'%p
  src[id]=s=Path('work/text/'+id+'.txt').read_text()
  lines=list(layout(id))
  assert Counter(''.join(s.split()))==Counter(''.join(flat(lines).split())),id
  assert Path('work/images/'+id+'.jpg').read_bytes().endswith(b'\xff\xd9')
  for i,x,y,z,h,t in lines:
   positions[d,p,i]=(-round(y/3),x)
   alllines[d,p,i]=t
  role=('前付・利用条件・目次' if p<5 else '本文・利用条件境界' if p==80 else '利用条件（別管理）' if 80<p<87 else '利用条件追補・索引' if p==87 else '索引' if p>=88 else '本文') if d=='G' else ('表1' if 17<=p<=47 else '付録A' if p>=58 else '本文・前付')
  pages.append([id,p,p if d=='N' else p-4 if p>=5 else ['','','i','ii'][p-1],role,len(s),len(lines),'空白を除く文字の種類・個数一致','images/'+id+'.jpg','text/'+id+'.txt'])
  if role=='表1' or p>=59 and d=='N' or d=='G' and 5<=p<=80:
   issues.append([id,role,'表列・行継続・脚注・コード空白の該当箇所は画像優先','機械照合済／目視未承認'])
csvout('work/pages','頁ID PDF頁 印刷頁 区分 文字数 座標行数 照合 画像 本文',pages)
csvout('work/extraction_issues','頁ID 区分 注意 状態',issues)
for k,(sec,l,r) in matrix.items():
 assert l and r and sec!='?'
 nasa[k]=[sec,loc(l+r),flat(l),flat(r),ref(l),ref(r)]
 for side,lines in [('要求',l),('保証',r)]:
  for p,i,t in lines:used['N',p,i]=k+side
for id,s in src.items():
 if id.startswith('N') and not 17<=int(id[1:])<=47:
  p=int(id[1:]);nasa[id]=['付録A' if p>=58 else '頁全体',str(p),s,'','','']
for k,t,p in [('SASS-01','The responsible project manager shall',16),('4.5a','The SMA TA for the project shall',56)]:
 nasa[k]=[k,str(p),t+src['N%03d'%p].split(t)[1].split('. ')[0].split('.\n')[0]+'.','','','']
iv='\n'.join(re.sub(r'NASA-STD-8739.8B|\d+ of 65','',src['N%03d'%p]) for p in range(50,57))
for m in re.finditer(r'(?m)^(4\.4\.2\.\d+) (.+?)(?=\n(?:4\.4\.2\.\d+ |4\.5 Principles))',iv,re.S):
 k=m[1];p=next(p for p in range(50,57) if k+' ' in src['N%03d'%p])
 nasa[k]=[k,str(p),m[2].replace('\n',' '),'','','']
assert '4.4.2.49' in nasa
nasa['4.5b']=['4.5','57',src['N057'].split('If a system or subsystem')[-1].join(['If a system or subsystem','']).split('the modified requirements.')[0]+'the modified requirements.','','','']
csvout('work/nasa','NASA_ID 節またはNPR節 PDF開始頁等 原文または表1要求 保証安全作業 要求頁行 保証頁行',[[k]+v for k,v in nasa.items()])
tasks=[]
for k,(sec,l,r) in matrix.items():
 for a in re.split(r'(?<!\S)(?=\d+\. [A-Z])',flat(r)):
  if a:tasks.append([k,len(tasks)+1,loc(r),a])
csvout('work/tasks','SWE 作業連番 PDF頁 保証安全作業',tasks)
topic={}
for line in Path('tools/topics.txt').read_text().splitlines():
 rg,c,keys,label=line.split(' ',3);n=list(map(int,rg.split('-')))
 for j in range(n[0],n[-1]+1):topic[j]=c,keys.split(',') if keys!='-' else [],label
assert len(groups)==len(topic)==1026
def order(l):return sorted(l,key=lambda z:(z[0],positions['G',z[0],z[1]]))
# Rebuild the long options table in visual order.
options=[]
for row in order(sum([l for s,l in groups[168:544]],[])):
 p,i,t=row
 if positions['G',p,i][1]<100 and t.startswith('‘') or not options:options.append([])
 options[-1].append(row)
print('options',len(options),[flat(l) for l in options if len(flat(l))>270][:3])
special={92:91,952:956,953:957,963:967}
for j,target in special.items():
 for row in groups[j-1][1]:
  dest=970 if row[-1]=='‘check’' else target if row[-1]=='‘dist’' or j!=963 else 962
  groups[dest-1][1].append(row)
for j in [947]:
 for row in groups[j-1][1][:]:
  if row[-1]=='‘clean’':
   groups[j-1][1].remove(row);groups[947][1].append(row)
def move(a,b,test):
 for row in groups[a-1][1][:]:
  if test(row):
   groups[a-1][1].remove(row);groups[b-1][1].append(row)
move(957,951,lambda r:r[1]!=4 and r[1]<13)
move(962,967,lambda r:r[2]=='‘dist’')
for j in [660,921,926]:
 move(j+1,j,lambda r:r[1] not in [11,4,23])
 move(j+1,j+2,lambda r:True)
 special[j+1]=0
def stream():
 for j,(s,l) in enumerate(groups,1):
  if j==169:
   for a,b in enumerate(options,1):yield 169,'OPT%03d'%a,s,b
  if 169<=j<=544 or j in special:continue
  if 128<=j<=158:s='4.8.1'
  if 159<=j<=163:s='4.8.2'
  yield j,'G%04d'%j,s,order(l)
why={
'013':'全ライフサイクルの計画を作成・維持・実行してもGNUの保守手続は決まらない',
'027':'対象部品の取得・使用時に利用文書や権利条件を確認する。FSF等が指定する手段や文面は確定しない',
'148':'NASA内の再利用候補の情報であり、第三者の権利表示や使用言語の記録からGNU独自の選択は導けない',
'055':'顧客環境での要求妥当性を確認しても、対応するOS・規格や互換化の方法は特定されない',
'057':'アーキテクチャを記録しインタフェースを評価しても、利用者向けの操作や実装方式までは定まらない',
'058':'詳細設計の記録だけでは関数の再入性を保証しない',
'061':'選択した規約を定義・遵守する。別の書式や言語規則を選択してもこの要求は満たし得る',
'134':'安全又はミッション上重要なソフトウェアの初期化・安全状態への終了・メモリ変更検出・入出力検査・例外処理等を求める。個別のAPIや診断書式は特定しない',
'207':'安全なコーディング慣行の特定・記録・実施が対象であり、具体的なファイル操作や権限の制御方法には選択の余地がある',
'185':'静的解析による規約適合の検証であり、特定の一時ファイル生成手段は指定しない',
'063':'リリースごとに版の説明を用意する。文書による提供でも成立し得るためコマンド出力やファイル名は確定しない',
'081':'管理対象とその版の識別であり、外部の識別子体系や配布形式までは定めない',
'135':'静的解析と結果への対処を求めるが、個別警告に応じたソース修正の判断までは定めない',
'077':'運用保守に必要な記録を製品とともに顧客に納入する。記録の媒体・章構成・執筆方法は指定しない',
'080':'ソフトウェア製品の変更を追跡・評価する。追跡用データベース等でも成立し、ソース単位の履歴様式までは定めない',
'083':'構成状態の記録を維持する。変更履歴の記法・ファイル名や記載順は定めない',
'085':'納入物の保管・取扱い・納入・リリース・保守手順を確立し実施する。異なる構築ツールや配布形式でも手順を設けられる',
'066':'要求に対する試験が必要だが、導入前に起動する自己テストとは実行条件が異なる',
'062':'単体試験を要求するが、自己テストの単位や起動ターゲットの指定はない',
'157':'通信機能のあるシステムの不正アクセス防止が対象であり、配布物の公開範囲はこの条項だけで決まらない',
'N006':'§1.3は文書様式の決定をプログラム又はプロジェクトに委ねる',
'4.4.2.32':'IV&V提供者がコードの規約適合を検証する。採用する書式の列挙ではない',
'4.4.2.29':'IV&V提供者によるインタフェースの正確性等の検証。特定のインタフェースを選ぶ義務とは異なる',
'4.4.2.33':'IV&V提供者がコードのセキュリティリスクの特定と軽減を検証する。対策の方式は一意でない'}
shared={7:'規約を定め守る',73:'呼出し失敗時のエラー処理（k）',74:'メモリ確保エラーの処理（k）',78:'起動・再起動時の初期化（a）',85:'セキュリティ上の問題を防ぐ実装',86:'セキュリティ上の問題を防ぐ実装',117:'安全な実装による特権の制御',166:'第三者部品の利用条件の確認（027 c）',167:'第三者部品の利用条件の確認（027 c）',576:'選択した規約の遵守',698:'対象部品の使用説明（027 b）',970:'ソフトウェアの試験',990:'リリース版の識別'}
def overlap(j):
 if j in shared:return shared[j]
 if 695<=j<=697:return 'エラー処理（k）'
 if j<=739:return '版別の変更情報'
 if j<900:return '変更の追跡・記録'
 if 993<=j<=997:return '使用目的に必要な文書の提供'
 return '配布手順と配布物の管理'
fallback={76:'失敗時の終了・対話ループ復帰',82:'即時中止',563:'致命的エラー'}
mapping={'A':'重複候補','B':'変換後重複候補','C':'差分候補','D':'新規候補','E':'競合審議','F':'参考に保存','U':'判断保留'}
def scope(j,s):
 if j in (17,18,19,20,21,22,23):return 'FSF著作物への寄稿'
 if s in ('1','2','2.1','2.3','2.4','4.10','4.11','8','6.4','6.6'):return 'GNUの文書・運営方針'
 if s.startswith('7.2'):return 'Makefileを用いる場合'
 if s.startswith('7'):return 'GNUパッケージの構築・配布'
 if s.startswith('6.8'):return '変更記録を扱う場合'
 if s.startswith('6'):return '文書作成時'
 if s.startswith('5'):return 'C等の該当実装'
 return titles[s].split(' ',1)[1]+'（個別条件は原文）'
topic[24]=('D',['027'],'寄稿時の保守者資料の参照')
topic[816]=('D',['085'],'各種システムへの設定・Makefileとリリース準備')
explicitF=set('37.1 37.2 37.3 38.1 67.1 67.2 67.3 68.1 69.1 73.3 85.1 125.1 166.3 647.1 647.4 695.2 697.2 723.1 723.3 723.4 740.3 740.4 749.1 749.2 750.2 750.3 752.1 752.2 758.2 758.6 759.1 759.2 759.3 759.4 759.5 761.2 761.3 761.4 795.2 795.3 816.1 969.2 992.3 998.3 1001.2 1002.2 1002.3 1002.4 1004.2'.split())
explicitF.update('''2.2 4.2 14.2 20.2 24.1 27.3 28.2 33.1 33.2 33.3 41.1 46.3 48.1 55.1 55.2 61.1 71.2 79.3 83.2 106.2 114.2 115.1 115.3 123.3 123.4 124.2 124.3 130.4 142.1 164.1 165.2 569.3 571.2 589.1 589.2 594.2 599.4 600.3 607.2 609.1 609.3 609.5 631.2 635.1 637.2 644.3 648.2 650.3 652.2 668.1 669.1 676.1 676.2 679.1 694.3 699.3 699.5 707.1 709.2 713.1 714.3 715.3 725.3 725.4 729.2 736.1 775.2 776.1 785.1 789.3 798.1 807.2 813.2 814.1 818.1 819.3 820.4 822.2 830.2 830.3 835.2 836.3 837.2 837.3 843.1 848.1 849.3 850.2 855.1 862.3 893.1 894.3 897.1 903.3 905.1 910.2 911.2 914.2 916.5 939.2 942.5 943.7 944.4 973.2 978.2 985.1 1007.1 1008.1 1008.3 1013.1 1015.1 1015.2 1015.3 1019.2 1020.1 1020.3 1023.3 1025.1 1025.2'''.split())
def decide(j,s,t,a):
 c,keys,label=topic[j];keys=keys.copy()
 if j==668:c,keys,label='D',['055'],'移植性資料の参照指示'
 if j==947:label='install-stripの処理とスクリプトの扱い'
 if j in [21,23,26,42,60,88,107,137,162,167,578,579,582,584,586,588,590,592,604,612,613,616,618,619,622,623,630,634,649,653,655,657,659,674,678,680,682,683,684,686,688,730,788,797,829,847,860,865,867,871,883,886,888,937,958,961,964,965,988]:c='F';keys=[]
 if str(j)+'.'+str(a) in explicitF and not re.search(r'please |should |must |don’t |do not |never ',t,re.I):c='F';keys=[]
 if j==1000 and a==3:c='D';keys=['085'];label='配布ディレクトリを全員書込可能にする旧推奨の撤回'
 if j in [751,753,754,755,756,757,761,739,967,968,1002] or (j==997 and a>1):
  if c=='C':c='D'
 if j==7 and 'document them' in t:label='規約の一貫適用と可能な限りの文書化'
 if j==73 and 'system error text' in t:c='D';label='システムエラー文・ファイル名・ユーティリティ名を診断に含める'
 if j==82 and 'comments in the source' in t:c='D';keys=['061'];label='異常の説明をソースコメントに記す'
 if j==738 and t.startswith(('Don’t discard','In each')):c='D';label='NEWSへの追記位置・過去の項目の保持'
 if j==76 and 'interactive' in t:label='非対話時は致命的エラー' if 'noninteractive' in t else '対話時はコマンド中断後に受付へ戻す'
 if j==1000 and t.startswith('We used'):c='F';keys=[]
 if (c!='F' and re.match(r'^(This (?:way|allows|means that people)|The (?:purpose|reason) (?:of this|for this|this)|For (?:example|instance),|Here is an example|That way,|These checks indicate|Whoever wants|The relevant data|There is usually no point|It is surely incomplete|Here is a table)',t) and not re.search(r'must|should|please|don’t|do not|never|need to',t,re.I)):c='F';keys=[]
 if c!='F' and (re.match(r'^(?:See (?:Section|https)|Historically,|The reason |This is because |In the past,|Here (?:is|are) |For instance,|This makes it |This allows |For example:|An example |The following (?:is|example)|It is possible to |That is why |This is useful |This is important |This is especially |This is a |This is the |This was |This has |This can |This will |This would |One reason |The problem |In particular, this |Another example |For more information|Here’s an example|The advantage |The disadvantage |The effect |In this example|We used to |We have found |As a result,|We use |This means that you can )',t) or re.match(r'^(?:[{}#]|if \(|int |printf \(|/[*]|foo |\$\()',t)) and not re.search(r'do not|don’t|should|please|must|never|need to|use the|try to',t,re.I):c='F';keys=[]
 if c=='F':return c,[],label,'説明・背景・例・一覧として親項目とともに保存。単独の追加条項には数えない。','—'
 for k,v in [('061','4.4.2.32'),('057','4.4.2.29'),('207','4.4.2.33'),('077','N006')]:
  if k in keys:keys.append(v)
 r=why[keys[0]]+'。'
 if c=='D':r+='「'+label+'」に対応する具体的指定は両者の比較で未確認。';rev='この指定だけではNASA側の要求全体を満たさない。'
 if c=='C':r+='共通点は「'+overlap(j)+'」。抽象化すると「'+label+'」の具体条件が失われる。';rev='GNUの個別手順からNASAの適用範囲全体・保証作業までは導けない。'
 if c=='U':
  r+= ('「'+fallback[j]+'」で安全状態を保証できるかは対象機能と終了時の状態に依存する（c・j・k・l）。' if j in fallback else '配布対象・閲覧を許可された範囲と通信機能の有無が必要。ローカルな読取許可と不正アクセスを同一視しない。')
  rev='適用条件不足のため両立・競合とも未確定。'
 return c,keys,label,r,rev
records=[];gnu=[];links=[];search=[];reverse=defaultdict(set);parents={};hits=defaultdict(set)
corpus={k:re.sub(r'-\n','',v).lower() for k,v in src.items() if k.startswith('N')}
vocab=Counter(re.findall('[a-zA-Z_]{4,}',' '.join(src.values()).lower()))
stop=set('these other about using there those under example should would must shall could have does which when where also with make they from that need this some your will only then more into such file program software'.split())
wordindex=defaultdict(list)
for id,body in corpus.items():
 for w in set(re.findall(r'\b[a-z_]+\b',body)):wordindex[w].append(id)
for j,g,s,l in stream():
 text=flat(l);parents[g]=text
 for p,i,t in l:
  assert ('G',p,i) not in used
  used['G',p,i]=g
 pieces=[text] if topic[j][0]=='F' and j!=668 or j in [741,742,743,744,745,746,747,748] else re.split(r'(?<=[.!?]) +(?=[A-Z][a-z]|GNU |FSF |[A-Z]+\b)',text)
 for a,t in enumerate(pieces,1):
  gid=g+'.%02d'%a
  c,keys,label,r,rev=decide(j,s,t,a)
  conditions=re.findall(r'\b(?:if|unless|when|except|provided|before|after|while|instead of)\b[^,.;]{0,125}',t,re.I)
  markers=re.findall(r'\b(?:must not|should not|do not|don’t|must|should|please|shall|never|may|can|try to|avoid|need not|prefer|recommended|ought to)\b',t,re.I)
  q=sorted(set(re.findall('[a-zA-Z_]{4,}',t.lower()))-stop,key=lambda w:(vocab[w],w))[:5]
  found=[]
  if c!='F':
   for w in q:
    match=wordindex[w]
    found.append(w+'='+(','.join(match) or '0'))
    for z in match:hits[z].add(gid)
  for k in keys:
   links.append([gid,g,k,nasa[k][1],c,{'D':'近接候補・同等性を棄却','C':'部分対応・適用条件を照合','U':'両立性確認待ち'}[c],why[k]])
   reverse[k].add(gid)
  scope1=scope(j,s)
  action=mapping[c] if c!='D' or not ('GNU' in scope1 or 'FSF' in scope1) else '固有条件付き候補'
  gnu.append([gid,g,titles[s],loc(l),','.join(str(int(p)-4) for p in loc(l).split(',')),ref(l),scope1,label,' / '.join(markers) or '原文で確認',' / '.join(conditions),t,text])
  search.append([gid,'N001–N065' if c!='F' else '参考', ' | '.join(found),','.join(keys),r])
  records.append([gid,g,s,loc(l),c,label,t,keys,r,rev,action,scope1,'未レビュー'])
csvout('work/gnu','GNU_ID 親ID 節 PDF頁 印刷頁 親の頁行 適用場面 日本語論点 表現手掛かり 条件手掛かり 英文 親ブロック',gnu)
csvout('review/links','GNU_ID 親ID NASA_ID NASA頁 分類 関係 NASA側の範囲と限界',links)
csvout('review/search','GNU_ID 機械検索範囲 原語と該当頁 候補ID 判定理由',search)
csvout('review/decisions','GNU_ID 親ID 節 PDF頁 主分類 論点 原文 NASA_ID NASAからGNUへの判定 GNUからNASAへの判定 編集案 適用場面 状態',[a[:7]+[','.join(a[7])]+a[8:] for a in records])
csvout('review/reverse','NASA_ID PDF頁 対応または近接GNU_ID 当該頁の語一致件数のみ',[ [k,v[1],' '.join(sorted(reverse[k])) or '主候補なし',len(set().union(*[hits['N%03d'%int(z)] for z in v[1].split(',')]))] for k,v in nasa.items()])
idx=[]
for (d,p,i),t in alllines.items():
 val=used.get((d,p,i))
 if not val:
  if d=='G':
   val='前付' if p<=4 else '柱' if positions[d,p,i][0]<-238 else '利用条件' if p>=80 and (p<87 or p==87 and i<=21) else '索引' if p>=87 else '節見出し'
  else:val='表見出し・頁番号・識別欄' if 17<=p<=47 else 'N%03d'%p
 idx.append([d,p,i,val,t])
csvout('work/lines','文書 PDF頁 座標行 所属 原文',idx)
if not Path('review/reviews.csv').exists():csvout('review/reviews','GNU_ID 確認者 日時 結果 修正分類 理由 版',[])
count=Counter(r[4] for r in records)
print(len(matrix),len(tasks),len(records),len(links),count)
print('U',[(a[0],a[6][:47]) for a in records if a[4]=='U'])
print('miss',[(p,t[:30]) for d,p,i,v,t in idx if v=='節見出し' and not re.match('[1-8]',t)])
print('F?',[(a[0],a[6][:48]) for a in records if a[4]=='F' and re.search(r'must |should |please |do not |don’t ',a[6],re.I)])
assert len(set(a[0] for a in records))==len(records)
assert all(bool(a[7])==(a[4]!='F') for a in records)
payload=json.dumps([records,nasa,parents,titles,{'A':'既充足','B':'変換後同等','C':'部分一致','D':'対応指定未確認','E':'競合','F':'参考','U':'保留'},why],ensure_ascii=False).replace('<','\\u003c')
bulk=None
if Path('review/approved.json').exists():
 approved=json.loads(Path('review/approved.json').read_text())['answers']
 if [(a['id'],a['category']) for a in approved]==[(r[0],r[4]) for r in records] and all(a['result']=='承認' for a in approved):
  import hashlib
  if hashlib.sha256(Path('review/decisions.csv').read_bytes()).hexdigest()=='c75a4fae6862c89a08b0e02833b493a75bee8aa299dbc6b27950316d44beec94':
   bulk={k:approved[0][k] for k in ['result','note','date','name']}
Path('review/index.html').write_text(Path('tools/view.html').read_text().replace('BULK_INFO',json.dumps(bulk,ensure_ascii=False)).replace('PAYLOAD',payload))
Path('review/issues.md').write_text('# 工程4の保留事項と集計\n\n'+f'工程4終了時点の記録。工程5の承認状況は [承認記録](reviews.csv) を参照。GNU本文 {len(parents)} ブロックから {len(records)} 判定単位。NASA表1 {len(matrix)} 行、保証作業の分割候補 {len(tasks)} 件。対応リンク {len(links)} 件。\n\n'+'　'.join(k+' '+str(count[k]) for k in 'ABCDEFGU' if k!='G')+'\n\n## 保留\n\n'+'\n\n'.join(f'### {x[0]}　GNU PDF p.{x[3]}\n\n{x[6]}\n\n{x[8]}' for x in records if x[4]=='U')+'''

## 工程5で優先して確認する点

- Uの判定を解消するには適用先と終了時の状態又は配布対象が必要。原典外の事実を補わず、不明なら保留を維持する。
- Cは手段と目的の混同、Dは類義表現の見逃し、Fは例中の指示の見逃しに注意。GNU §4.10の一覧は §4.8 の命名指示と併読する。§5.1の書式推奨の扱いはG0575を併読する。
- GNU §6.8の箇条書きはG0741、§7.3のREADME項目はG0993の条件を引き継ぐ。表・リスト・コードの空白、字下げ、頁またぎは原画像を優先する。NASA表1のSWE-052内のクラス対応はPDF p.33で確認する。
- 154頁でテキストと座標行の非空白文字の出現数を照合。両方ともPDFKit由来のため、同じ文字化け、列の誤対応や順序誤りは検出できない。全頁の目視照合は未完了。
- 自動判定を含む。複文の分割不足や説明文の過分割、同じ論点内での判定理由の共用があり得る。件数は要求事項の確定数ではない。
''')
# Independent reverse lookup from every NASA entry to GNU, including unselected candidates.
import math
def terms(s):
 return set(re.findall(r'\b[a-z]{4,}\b',s.lower()))-stop-set('manager project confirm assess verify nasa required requirements projects'.split())
posting=defaultdict(set)
for id,g,s,p,c,label,t,*rest in records:
 if c!='F':
  for w in terms(t):posting[w].add(id)
candidates=[]
for k,v in nasa.items():
 score=Counter();common=defaultdict(list)
 for w in sorted(terms(v[2]+' '+v[3])):
  ids=posting[w]
  for gid in sorted(ids):
   score[gid]+=math.log(len(records)/len(ids));common[gid].append(w)
 for gid,value in score.most_common(5):
  candidates.append([k,gid,round(value,3),' '.join(common[gid]),'主候補' if gid in reverse[k] else '語一致のみ・未承認'])
 if not score:candidates.append([k,'',0,'','共通語なし'])
csvout('review/reverse_candidates','NASA_ID GNU_ID 重み 共通語 判定との関係',candidates)
assert {x[0] for x in candidates}==set(nasa)
assert {x[0] for x in records if x[4]!='F'}=={x[0] for x in links}
assert len([k for k in nasa if k.startswith('4.4.2.')])==49
assert all(l[2] in nasa for l in links)
assert len(pages)==154
assert all(v=='未レビュー' for *_,v in records)
