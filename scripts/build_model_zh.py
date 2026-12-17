"""Build the Chinese model homepage from shared English markup and translations."""
from pathlib import Path
import json,re,html
ROOT=Path(__file__).resolve().parents[1]
D=json.loads((ROOT/'data/model-zh.json').read_text())
source=(ROOT/'model.html').read_text()
bar='<div class="language-switch" role="group" aria-label="Language / 语言"><a href="./" lang="zh-CN" hreflang="zh-CN">中文</a><a href="model.html" lang="en" hreflang="en" aria-current="page">EN</a></div>'
if 'class="language-switch"' not in source:source=source.replace('<button class="mobile-menu"',bar+'<button class="mobile-menu"',1)
if 'hreflang="zh-CN" rel="alternate"' not in source:source=source.replace('</head>','<link hreflang="zh-CN" rel="alternate" href="https://xinghe-science.github.io/"><link hreflang="en" rel="alternate" href="https://xinghe-science.github.io/model.html"></head>')
source=re.sub(r'site\.(css|js)\?v=[^"\s]+',r'site.\1?v=20261208-opdinit1',source)
(ROOT/'model.html').write_text(source)
# Only translate text nodes outside code, scripts, style and mathematical notation.
parts=re.split(r'(<[^>]+>)',source);skip=[]
for i,part in enumerate(parts):
 if part.startswith('<'):
  close=re.match(r'</(\w+)',part);start=re.match(r'<(\w+)\b',part)
  if close and skip and close[1]==skip[-1]:skip.pop()
  elif start and start[1] in ['script','style','code','math']:skip.append(start[1])
  if not skip:
   def attr(m):
    raw=html.unescape(m[2]);return m[1]+'"'+html.escape(D.get(raw,raw),quote=True)+'"'
   parts[i]=re.sub(r'((?:aria-label|title|alt)=)"([^"]*)"',attr,part)
 elif not skip:
  decoded=html.unescape(part);key=decoded.strip()
  if key in D:parts[i]=decoded[:len(decoded)-len(decoded.lstrip())]+html.escape(D[key],quote=False)+decoded[len(decoded.rstrip()):]
zh=''.join(parts).replace('<html lang="en">','<html lang="zh-CN">')
zh=zh.replace('href="./" lang="zh-CN" hreflang="zh-CN"','href="./" lang="zh-CN" hreflang="zh-CN" aria-current="page"').replace('href="model.html" lang="en" hreflang="en" aria-current="page"','href="model.html" lang="en" hreflang="en"')
zh=zh.replace('<script src="static/js/site.js','<script src="static/js/model-zh.js?v=1" defer></script><script src="static/js/site.js')
zh=zh.replace('rel="canonical" href="https://xinghe-science.github.io/model.html"','rel="canonical" href="https://xinghe-science.github.io/"').replace('property="og:url" content="https://xinghe-science.github.io/model.html"','property="og:url" content="https://xinghe-science.github.io/"')
zh=zh.replace('"url":"https://xinghe-science.github.io/model.html"', '"url":"https://xinghe-science.github.io/"')
zh=re.sub(r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*',r'\1星河 Xinghe-X1-4B 端侧科学基础模型，全部后训练基于国产昇腾算力完成，融合科学 Reasoning 与 Agentic 能力。',zh)
zh=zh.replace('Xinghe-X1-4B · An On-Device Scientific Foundation Model','Xinghe-X1-4B · 端侧科学基础模型')
for metric in ['accuracy','length']:
 for size in ['','-mobile']:
  filename=f'training-{metric}{size}.svg';asset=(ROOT/'static/images'/filename).read_text()
  for a,b in [('Base','基座'),('Later checkpoint','后期检查点'),('Training progression (schematic)','训练进程（示意）'),('Accuracy (%)','准确率 (%)'),('Mean response tokens','平均输出 tokens')]:asset=asset.replace('>'+a+'<','>'+b+'<')
  dest=filename.replace('.svg','-zh.svg');(ROOT/'static/images'/dest).write_text(asset);zh=zh.replace(filename,dest)
zh=zh.replace('expert-tradeoff-en.svg','expert-tradeoff-zh.svg').replace('expert-tradeoff-en-mobile.svg','expert-tradeoff-zh-mobile.svg')
zh=zh.replace('expert-specialization-en.svg','expert-specialization-zh.svg').replace('expert-specialization-en-mobile.svg','expert-specialization-zh-mobile.svg')
for metric in ['reasoning','agentic']:
 zh=zh.replace(f'two-route-{metric}-en.svg',f'two-route-{metric}-zh.svg').replace(f'two-route-{metric}-en-mobile.svg',f'two-route-{metric}-zh-mobile.svg')
for metric in ['directions','support']:
 zh=zh.replace(f'parameter-{metric}-en.svg',f'parameter-{metric}-zh.svg').replace(f'parameter-{metric}-en-mobile.svg',f'parameter-{metric}-zh-mobile.svg')
for metric in ['reasoning','agentic']:
 zh=zh.replace(f'opd-init-{metric}-en.svg',f'opd-init-{metric}-zh.svg').replace(f'opd-init-{metric}-en-mobile.svg',f'opd-init-{metric}-zh-mobile.svg')
(ROOT/'index.html').write_text(re.sub(r'(?m)^[ \t]+$', '', zh))
(ROOT/'static/js/model-zh.js').write_text('"use strict";\nwindow.MODEL_I18N = '+json.dumps(D,ensure_ascii=False)+';\n')
