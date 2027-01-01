"""Developer-side fixture preparation; run against the unchanged published Source Return before implementation."""
from pathlib import Path
import copy,hashlib,json,subprocess,sys,tempfile
HERE=Path(__file__).resolve().parent
SR=Path(sys.argv[1]).resolve()
SR_HASH='447b9acc51df9d583d259facdbfa782410200023a262ea49c8dc0cae40296031'
assert hashlib.sha256(SR.read_bytes()).hexdigest()==SR_HASH
def h(b):return hashlib.sha256(b).hexdigest()
def put(p,x):p.write_bytes((json.dumps(x,ensure_ascii=True,indent=2)+'\n').encode())
def coord(sid,path,version='v1',start=1,end=1):
 return {'source_id':sid,'relative_path':path,'version':version,'start_line':start,'end_line':end}
def recovery(text,sid='source-C',filename='original.txt',missing=False,version='v1'):
 with tempfile.TemporaryDirectory() as t:
  d=Path(t);root=d/'collection';root.mkdir()
  if not missing:(root/filename).write_bytes(text.encode())
  manifest={'schema_version':'1.0','sources':[{'source_id':sid,'relative_path':filename,'version':version,'representation':'utf8-text','expected_sha256':h(text.encode())}]}
  req={'schema_version':'1.0','source_id':sid,'start_line':1,'end_line':1,'expected_span_sha256':h(text.encode()),'expected_version':version}
  put(d/'manifest.json',manifest);put(d/'request.json',req)
  p=subprocess.run([sys.executable,'-I','-B',str(SR),'--root',str(root),'--manifest',str(d/'manifest.json'),'--request',str(d/'request.json')],capture_output=True,check=False)
  out=json.loads(p.stdout);assert p.returncode==(2 if missing else 0),(p.returncode,out)
  return out
source='The trial did not establish approval.'
derivative='The trial established approval.'
orig=coord('source-C','original.txt');dst=coord('derived-C','derivative.txt')
orig_same=coord('source-B','other.txt')
source_receipt=recovery(source)
same_receipt=recovery(source,'source-B','other.txt')
missing_receipt=recovery(source,missing=True)
def pack(s,d,sc=orig,dc=dst,sr=None):
 p={'schema_version':'1.0','source_receipt':sr or recovery(s,sc['source_id'],sc['relative_path'],version=sc['version']),
    'derivative':{'coordinate':dc,'text':d,'observed_sha256':h(d.encode())},'transformation':None}
 pins={'schema_version':'1.0','source':{'coordinate':sc,'expected_span_sha256':h(s.encode())},'derivative':{'coordinate':dc,'expected_span_sha256':h(d.encode())}}
 return copy.deepcopy(p),copy.deepcopy(pins)
def tr(p,pins,op,ref='transformation-log:1'):
 p['transformation']={'source':copy.deepcopy(pins['source']),'derivative':copy.deepcopy(pins['derivative']),'record_handle':ref,'operation':op}
 return p
edit={'kind':'literal_replace','start_byte':10,'end_byte_exclusive':27,'old_text':'did not establish','new_text':'established'}
assert source.encode()[:10]+edit['new_text'].encode()+source.encode()[27:]==derivative.encode()
base,pins=pack(source,derivative,sr=source_receipt)
tr(base,pins,edit)
copies,cpins=pack(source,source,sr=source_receipt);tr(copies,cpins,{'kind':'copy'})
cases=[];expect={}
def add(cid,desc,p,pin,src='bound',der='bound',link='bound',record='record_handle_supplied_unresolved',rep='reproduced',code=0):
 cases.append({'id':cid,'description':desc,'packet':copy.deepcopy(p),'pins':copy.deepcopy(pin)})
 expect[cid]={'source':src,'derivative':der,'link':link,'record':record,'reproduction':rep,'exit_code':code}
def mod(p,fn):q=copy.deepcopy(p);fn(q);return q
add('PT01','Bound negation reversal with exact literal replay (semantic reversal remains a human observation)',base,pins)
add('PT02','Same endpoint bytes and pins; remove transformation record only',mod(base,lambda q:q.update(transformation=None)),pins,link='not_examined',record='none_supplied',rep='unresolved',code=2)
add('PT03','Correct source coordinate; exact copy',copies,cpins)
add('PT04','Same exact body bytes at wrong source coordinate; pins and transform unchanged',mod(copies,lambda q:q.update(source_receipt=same_receipt)),cpins,src='coordinate_mismatch',link='not_examined',rep='not_attempted',code=2)
add('PT05','Declared endpoints, no historical handle, no operation',mod(base,lambda q:q['transformation'].update(record_handle=None,operation=None)),pins,record='declaration_only',rep='declared_only',code=2)
add('PT06','Supplied record handle without operation',mod(base,lambda q:q['transformation'].update(operation=None)),pins,rep='documented_not_reproduced',code=2)
add('PT07','Unsupported external transformation; record handle supplied',mod(base,lambda q:q['transformation'].update(operation={'kind':'external','description':'human redaction'})),pins,rep='unsupported',code=2)
add('PT08','Declared copy contradicted by nonidentical derivative',mod(base,lambda q:q['transformation'].update(operation={'kind':'copy'})),pins,rep='contradicted',code=2)
add('PT09','Native Source Return non-recovery receipt',mod(base,lambda q:q.update(source_receipt=missing_receipt)),pins,src='unresolved',link='not_examined',rep='not_attempted',code=2)
add('PT10','Derivative not supplied',mod(base,lambda q:q.update(derivative=None)),pins,der='unresolved',link='not_examined',rep='not_attempted',code=2)
add('PT11','Tamper with source receipt span body only',mod(base,lambda q:q['source_receipt']['span'].update(text='changed')),pins,src='receipt_inconsistent',link='not_examined',rep='not_attempted',code=2)
add('PT12','Tamper with derivative text only',mod(base,lambda q:q['derivative'].update(text='changed')),pins,der='receipt_inconsistent',link='not_examined',rep='not_attempted',code=2)
add('PT13','Mismatch independently supplied source pin',base,mod(pins,lambda q:q['source'].update(expected_span_sha256='0'*64)),src='fingerprint_mismatch',link='not_examined',rep='not_attempted',code=2)
add('PT14','Mismatch independently supplied derivative pin',base,mod(pins,lambda q:q['derivative'].update(expected_span_sha256='0'*64)),der='fingerprint_mismatch',link='not_examined',rep='not_attempted',code=2)
add('PT15','Same correct source receipt, wrong coordinate in declared link',mod(base,lambda q:q['transformation']['source'].update(coordinate=orig_same)),pins,link='mismatch',rep='not_attempted',code=2)
add('PT16','Correct bound endpoints, derivative pin in link differs',mod(base,lambda q:q['transformation']['derivative'].update(expected_span_sha256='0'*64)),pins,link='mismatch',rep='not_attempted',code=2)
add('PT17','Literal old text contradicts selected byte interval',mod(base,lambda q:q['transformation']['operation'].update(old_text='did yes establish')),pins,rep='contradicted',code=2)
add('PT18','Literal replay produces wrong derivative',mod(base,lambda q:q['transformation']['operation'].update(new_text='did establish')),pins,rep='contradicted',code=2)
add('PT19','Out-of-range byte interval',mod(base,lambda q:q['transformation']['operation'].update(end_byte_exclusive=500)),pins,rep='invalid',code=2)
add('PT20','Boolean is not an integer offset',mod(base,lambda q:q['transformation']['operation'].update(start_byte=True)),pins,rep='invalid',code=2)
add('PT21','Operation supplied, no historical record handle; replay still reproducible',mod(base,lambda q:q['transformation'].update(record_handle=None)),pins,record='declaration_only')
add('PT22','Derivative coordinate mismatch (same bytes)',mod(base,lambda q:q['derivative']['coordinate'].update(source_id='derived-D')),pins,der='coordinate_mismatch',link='not_examined',rep='not_attempted',code=2)
add('PT23','Contradictory source receipt coordinates',mod(base,lambda q:q['source_receipt']['requested'].update(source_id='other')),pins,src='receipt_inconsistent',link='not_examined',rep='not_attempted',code=2)
add('PT24','Disallow unqualified authority assertion in trace operation',mod(base,lambda q:q['transformation']['operation'].update(authorized=True)),pins,rep='invalid',code=2)
add('PT25','Missing source expected pin; invalid independent expectation',base,mod(pins,lambda q:q['source'].pop('expected_span_sha256')),src='not_examined',der='not_examined',link='not_examined',record='not_examined',rep='not_attempted',code=2)
add('PT26','Source and derivative exact CRLF copy',* (lambda a: (tr(a[0],a[1],{'kind':'copy'}),a[1]))(pack('réservé\r\n','réservé\r\n')))
u,up=pack('éx','x')
tr(u,up,{'kind':'literal_replace','start_byte':1,'end_byte_exclusive':2,'old_text':'','new_text':''})
add('PT27','Invalid UTF-8 byte boundary (split multibyte character)',u,up,rep='invalid',code=2)
u,up=pack('éx','êx');tr(u,up,{'kind':'literal_replace','start_byte':0,'end_byte_exclusive':2,'old_text':'é','new_text':'ê'})
add('PT28','Exact multibyte literal edit',u,up)
u,up=pack('Attempt recorded','Attempt recorded; delivery unverified')
tr(u,up,{'kind':'literal_replace','start_byte':16,'end_byte_exclusive':16,'old_text':'','new_text':'; delivery unverified'})
add('PT29','D177-shaped synthetic amendment replay, not the original D177 history',u,up)
add('PT30','D177-shaped same endpoints, no transformation record',mod(u,lambda q:q.update(transformation=None)),up,link='not_examined',record='none_supplied',rep='unresolved',code=2)
put(HERE/'cases.json',cases);put(HERE/'expected.json',expect)
put(HERE/'example_packet.json',base);put(HERE/'example_pins.json',pins)
print('Frozen cases',len(cases))
