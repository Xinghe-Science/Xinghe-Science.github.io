"""Read-only CPU audit of base-relative task vectors, matching the merge manifest precision."""
from pathlib import Path
from contextlib import ExitStack
from collections import defaultdict
import json,sys,re,time,struct,math
import torch
from safetensors import safe_open
torch.set_num_threads(2)
import argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--project-root',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
root=args.project_root
manifest_path=root/'checkpoints/merged-ties020-mixed509-ties-d020-l100-20261106/merged_hf/ties_manifest.json'
m=json.loads(manifest_path.read_text());dirs=[Path(m[k]) for k in ['base','left','right']]+[manifest_path.parent]
def catalog(folder):
 out={}
 for p in folder.glob('*.safetensors'):
  with p.open('rb') as f:n=struct.unpack('<Q',f.read(8))[0];h=json.loads(f.read(n))
  for k,v in h.items():
   if k!='__metadata__':out[k]=(p,v)
 return out
cats=[catalog(p) for p in dirs];keys=sorted(cats[1]);assert len(keys)==m['tensor_count']
stats=defaultdict(lambda:defaultdict(float));start=time.time()
def add(s,b,a,c,f):
 ta=torch.where(a.abs()>=m['thresholds'][0],a,0);tc=torch.where(c.abs()>=m['thresholds'][1],c,0)
 ma=ta!=0;mc=tc!=0;both=ma&mc;ua=ma&~mc;uc=mc&~ma
 for key,val in [('n',a.numel()),('a_nonzero',(a!=0).sum()),('b_nonzero',(c!=0).sum()),('a_kept',ma.sum()),('b_kept',mc.sum()),('overlap',both.sum()),('a_only',ua.sum()),('b_only',uc.sum()),('conflict',(both&(ta.sign()!=tc.sign())).sum()),('final_nonzero',(f!=0).sum()),('final_from_a_only',((f!=0)&ua).sum()),('final_from_b_only',((f!=0)&uc).sum()),('final_outside_union',((f!=0)&~(ma|mc)).sum())]:s[key]+=float(val)
 for key,v in [('a2',a*a),('b2',c*c),('f2',f*f),('ab',a*c),('af',a*f),('bf',c*f),('ta2',ta*ta),('tb2',tc*tc),('tab',ta*tc),('unique_a_energy',ta[ua]**2),('unique_b_energy',tc[uc]**2)]:s[key]+=float(v.sum(dtype=torch.float64))
with ExitStack() as stack:
 readers={p:stack.enter_context(safe_open(str(p),framework='pt',device='cpu')) for cat in cats for p,_ in cat.values()}
 for idx,k in enumerate(keys,1):
  assert all(k in cat for cat in cats)
  ts=[readers[cat[k][0]].get_tensor(k).reshape(-1) for cat in cats]
  assert len({t.numel() for t in ts})==1
  match=re.search(r'\.layers\.(\d+)\.',k);group=f'layer_{int(match[1]):02d}' if match else 'embedding_head_and_other'
  for pos in range(0,ts[1].numel(),1048576):
   base=ts[0][pos:pos+1048576].to(ts[1].dtype).float()
   a,c,f=[t[pos:pos+1048576].float()-base for t in ts[1:]]
   add(stats[group],base,a,c,f)
  if idx%50==0:print(f'{idx}/{len(keys)} tensors, {time.time()-start:.1f}s',flush=True)
allstats=defaultdict(float)
for s in stats.values():
 for k,v in s.items():allstats[k]+=v
assert int(allstats['n'])==m['global_coordinates']
assert int(allstats['conflict'])==m['conflicting_trimmed_coordinates']
for k,expected in zip(['a_kept','b_kept'],m['retained_nonzero_counts']):assert int(allstats[k])==expected
for s in [allstats,*stats.values()]:
 s['raw_cosine']=s['ab']/math.sqrt(s['a2']*s['b2']) if s['a2']*s['b2'] else None
 s['trimmed_cosine']=s['tab']/math.sqrt(s['ta2']*s['tb2']) if s['ta2']*s['tb2'] else None
 s['support_jaccard']=s['overlap']/(s['a_kept']+s['b_kept']-s['overlap']) if s['a_kept']+s['b_kept'] else None
 s['conflict_rate_on_overlap']=s['conflict']/s['overlap'] if s['overlap'] else None
out={'scope':'Second-stage fusion: specialist-fused input A, mixed-task RL input B, final output F; all deltas relative to shared base cast to input BF16 before FP32 subtraction.','method':'Full common-coordinate CPU scan, FP32 products accumulated in FP64; no NPU, inference, or training.','tensor_count':len(keys),'global':dict(allstats),'groups':dict(stats),'manifest_stats':{k:m[k] for k in ['global_coordinates','retained_coordinate_fractions','retained_energy_fractions','thresholds','conflicting_trimmed_coordinates','excluded_base_only_tensors']},'elapsed_seconds':time.time()-start,'source_manifest':str(manifest_path),'source_weight_sha256_from_manifest':m['source_weight_sha256'],'output_weight_sha256_from_manifest':m['output_weight_sha256']}
args.output.write_text(json.dumps(out,indent=2));print(json.dumps({'completed':True,'elapsed':out['elapsed_seconds'],'global':out['global']}),flush=True)
