"""Summarize this project's dedicated Codex session without exporting message text."""
import json, os, sys
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter

thread = sys.argv[1] if len(sys.argv)>1 else os.environ['CODEX_THREAD_ID']
root = Path(__file__).resolve().parents[1]
log, = (Path.home()/'.codex/sessions').glob('*/*/*/*'+thread+'.jsonl')
tokens = Counter()
messages = Counter()
seen = set()
start = end = None
with log.open() as f:
    for line in f:
        if not line.endswith('\n'):
            continue
        r = json.loads(line)
        p = r['payload']
        k = p.get('type')
        if r['type']=='event_msg':
            if k=='task_started':
                start = start or r['timestamp']
                end = None
            if k=='task_complete':
                end = r['timestamp']
        if r['type']=='response_item':
            if k=='message' and p.get('role')=='user':
                body=''.join(c.get('text','') for c in p['content']).strip()
                if not body.startswith('<environment_context>'):
                    messages['user'] += 1
            if k=='message' and p.get('role')=='assistant':
                messages[p.get('phase') or 'assistant_other'] += 1
            if k in ('custom_tool_call','function_call'):
                messages['tools'] += 1
        if r['type']=='token_usage_record' and p['response_id'] not in seen:
            seen.add(p['response_id'])
            tokens.update({k:v for k,v in p['usage'].items() if type(v)==int})
stop = end or datetime.now(timezone.utc).isoformat()
def parse(s):
    return datetime.fromisoformat(s.replace('Z','+00:00'))
messages["total_messages"] = sum(v for k,v in messages.items() if k!="tools")
result = dict(thread=thread, status='complete' if end else 'snapshot', start=start, stop=stop,
              elapsed_seconds=round((parse(stop)-parse(start)).total_seconds(),3),
              responses=len(seen), tokens=tokens or None, messages=messages)
out = root/'records'/(thread+'.json')
out.write_text(json.dumps(result,indent=2)+'\n')
print(out.read_text())

# Separate turns to exclude idle time between user requests.
import csv
turns=[]
aborted=set()
with log.open() as f:
    for line in f:
        if not line.endswith('\n'):continue
        r=json.loads(line)
        p=r['payload']
        if r['type']=='event_msg' and p.get('type')=='task_started':
            turns.append([p['turn_id'],r['timestamp'],None,Counter(),Counter()])
        if not turns:continue
        t=turns[-1]
        if r['type']=='event_msg' and p.get('type')=='task_complete':t[2]=r['timestamp']
        if p.get('type')=='turn_aborted':
            t[2]=r['timestamp']
            aborted.add(t[0])
        if r['type']=='token_usage_record' and p['response_id'] in seen:
            seen.remove(p['response_id'])
            t[3].update({k:v for k,v in p['usage'].items() if type(v)==int})
        if r['type']=='response_item':
            if p.get('type')=='message' and p['role']=='user' and not p['content'][0].get('text','').strip().startswith('<environment_context>'):t[4]['user']+=1
            if p.get('type')=='message' and p['role']=='assistant':t[4]['assistant']+=1
            if p.get('type') in ('function_call','custom_tool_call'):t[4]['tools']+=1
with (root/'records/usage.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow('区分 turn_id 開始UTC 終了又は集計UTC 状態 経過秒 入力 内キャッシュ 出力 総トークン ユーザー 助手 メッセージ計 ツール'.split())
    for i,(tid,a,b,c,m) in enumerate(turns):
        w.writerow([['計画','工程1–4','中断','レビュー画面','一括承認','工程6–7','README作成','使用量確認'][i] if i<8 else str(i+1),tid,a,b or stop,'aborted' if tid in aborted else 'complete' if b else 'snapshot',round((parse(b or stop)-parse(a)).total_seconds(),3),*[c.get(k,'') for k in ['input_tokens','cached_input_tokens','output_tokens','total_tokens']],m['user'],m['assistant'],m['user']+m['assistant'],m['tools']])
