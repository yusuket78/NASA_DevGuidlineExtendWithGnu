import Foundation
import JavaScriptCore
let js=JSContext()!
js.exceptionHandler={_, e in print(e!);exit(1)}
let html=try String(contentsOfFile:"review/index.html",encoding:.utf8)
let source=html.components(separatedBy:"<script>")[1].components(separatedBy:"</script>")[0]
js.evaluateScript("""
var stub={},document={getElementById(x){return stub[x]||(stub[x]={value:'',add(){}})}};
var storage={},localStorage={setItem(k,v){storage[k]=v},getItem(k){return storage[k]}};
function Option(){};function scrollTo(){}
function assert(ok,msg){if(!ok)throw Error(msg)}
""")
js.evaluateScript(source)
js.evaluateScript("""
assert(rows.length===1681,'initial');
if(bulk){assert(Object.keys(answers).length===1681&&answers[rows[0][0]].result==='承認','bulk');answers={};reset()}

for(const row of data)assert(questions[row[4]].endsWith('？'),row[0]);
const first=rows[0][0],second=rows[1][0];
el('yes').onclick({detail:1});el('yes').onclick({detail:2});
assert(rows[0][0]===second&&answers[first].result==='承認','advance');
el('note').value='テスト,"引用"';el('no').onclick({detail:1});
assert(csv().includes('テスト,""引用""')&&csv().includes('否認'),'csv');
const restored=read(storage[storageKey]);assert(restored[second].result==='否認','reload');
el('undo').onclick();assert(!answers[second]&&rows[pos][0]===second,'undo');
state.value='承認';show();assert(rows.length===1,'filter');
answer('否認');assert(rows.length===0&&el('buttons').hidden,'change');
el('undo').onclick();assert(answers[first].result==='承認','undo edit');
reset();kind.value='U';show();assert(rows.length===5,'U');
for(let i=0;i<5;i++)answer('承認');
assert(!rows.length,'complete');
reset();q.value='SWE-061';show();assert(el('card').innerHTML.includes('G0007.01'),'search');
reset();const before=rows.length;el('skip').onclick();assert(pos===1&&rows.length===before,'skip');
localStorage.setItem=()=>{throw Error()};answer('否認');assert(el('save').className==='warning','storage');
""")
print("JS OK")
