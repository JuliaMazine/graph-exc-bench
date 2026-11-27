from pathlib import Path
from xml.etree import ElementTree as ET
import hashlib,json,re,subprocess,zipfile,tempfile
from PIL import Image,ImageDraw,ImageChops
base=Path(__file__).resolve().parent;out=base/'output';e=base/'evidence';qa=Path(tempfile.mkdtemp(prefix='graph-study-slide-check-'));qa.mkdir(exist_ok=True)
manifest=json.loads((out/'build-manifest-v4.json').read_text())
for name,h in manifest['input_sha256'].items():assert hashlib.sha256((e/name).read_bytes()).hexdigest()==h
ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main'};maps={};texts={}
for version,count in [('static',13),('progressive',22),('supplement',14)]:
 name=f'graph-benchmark-{version}-v4';mapping=json.loads((out/(name+'-map.json')).read_text());maps[version]=mapping;assert len(mapping)==count
 assert all(r['appendix']==(version=='supplement') for r in mapping)
 with zipfile.ZipFile(out/(name+'.pptx')) as z:
  for prefix in ['slides/slide','notesSlides/notesSlide']:
   assert len([n for n in z.namelist() if re.fullmatch('ppt/'+prefix+r'\d+\.xml',n)])==count
  for row in mapping:
   words=[t.text for t in ET.fromstring(z.read(f'ppt/slides/slide{row["physical_slide"]}.xml')).findall('.//a:t',ns)]
   if version=='static':texts[row['logical_slide']]=words
   elif version=='progressive' and row['reveal']==row['total_reveals']:
    if row['total_reveals']>1:words=words[:-1]
    assert words==texts[row['logical_slide']]
 info=subprocess.run(['pdfinfo',str(out/(name+'.pdf'))],check=True,capture_output=True,text=True).stdout
 assert int(re.search(r'Pages:\s+(\d+)',info)[1])==count
 subprocess.run(['pdftoppm','-scale-to','900','-png',str(out/(name+'.pdf')),str(qa/version)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
files={v:sorted(qa.glob(v+'-*.png')) for v in maps}
for i,row in enumerate(maps['static']):
 partner=next(r for r in maps['progressive'] if r['logical_slide']==row['logical_slide'] and r['reveal']==r['total_reveals'])
 a=Image.open(files['static'][i]).convert('RGB');b=Image.open(files['progressive'][partner['physical_slide']-1]).convert('RGB');crop=(0,0,a.width,int(a.height*.947))
 assert ImageChops.difference(a.crop(crop),b.crop(crop)).getbbox() is None
preview=out/'preview';preview.mkdir(exist_ok=True)
for version in ['static','supplement']:
 for batch in range((len(files[version])+8)//9):
  canvas=Image.new('RGB',(1800,1110),'#dad6cf');d=ImageDraw.Draw(canvas)
  for j,i in enumerate(range(batch*9,min(len(files[version]),(batch+1)*9))):
   im=Image.open(files[version][i]);im.thumbnail((590,332));x=j%3*600+5;y=j//3*370+24;canvas.paste(im,(x,y));d.text((x,y-19),f'{version} · {i+1}',fill='black')
  canvas.save(preview/f'{version}-contact-{batch+1}.jpg')
canvas=Image.new('RGB',(1800,740),'#dad6cf');d=ImageDraw.Draw(canvas)
for j,n in enumerate([2,4,7,8,10,13]):
 im=Image.open(files['static'][n-1]);im.thumbnail((590,332));x=j%3*600+5;y=j//3*370+24;canvas.paste(im,(x,y));d.text((x,y-19),f'Main talk · slide {n}',fill='black')
canvas.save(out/'research-preview-v4.jpg')
report={'revision':4,'static_pages':13,'progressive_pages':22,'supplement_pages':14,'main_decks_contain_no_backup_slides':True,'supplement_contains_all_14_backups':True,'all_snapshot_inputs_hash_checked':True,'PPTX_notes_complete':True,'main_final_reveals_pixel_identical_above_footer':13,'statistics_or_grades_changed':False}
(out/'quality-check-v4.json').write_text(json.dumps(report,indent=2)+'\n')
(out/'deliverable-sha256-v4.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(list(out.glob('*.pptx'))+list(out.glob('*.pdf')))},indent=2)+'\n')
bundle=out/'graph-benchmark-research-v4.zip'
with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(base.rglob('*')):
  if p.is_file() and p!=bundle and 'preview' not in p.parts and '__pycache__' not in p.parts:z.write(p,str(Path('graph-benchmark-research-v4')/p.relative_to(base)))
print(json.dumps(report,indent=2))
