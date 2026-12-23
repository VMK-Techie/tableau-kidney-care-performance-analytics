"""Build and independently reconcile the packaged Tableau workbook."""
from pathlib import Path
import copy, csv, math, re, sqlite3, uuid, zipfile
import xml.etree.ElementTree as E
from collections import defaultdict
ROOT=Path(__file__).resolve().parent
def el(p,tag,**attrs):return E.SubElement(p,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})
def uid(): return '{'+str(uuid.uuid4()).upper()+'}'
def simple(p):el(p,'simple-id',uuid=uid())
def rows(path):
 with path.open(newline='') as f:return list(csv.DictReader(f))
source={t:rows(ROOT/'Data'/f'{t}.csv') for t in ('Care','Delivery')}
catalog=rows(ROOT/'KPI-dictionary.csv')
# Additional measures preserve the original monthly grain and denominator.
extra=[
 ('Attributed population','Kidney failure member-months','KidneyFailureMonths','Member-months attributed to the kidney failure cohort.','Care','#,0'),
 ('Education outreach','Education incomplete rate','(EducationDue-EducationDone)/EducationDue','Share of due education opportunities incomplete at month end.','Care','0.0%'),
 ('Quality gap closure','Quality gaps completed','GapsClosed','Due care-plan tasks closed by month end.','Care','#,0'),
 ('Acute utilization','Emergency visits','EDVisits','Emergency department visit events by event month.','Care','#,0'),
 ('Discharge follow-up','Timely follow-up completions','Followups','Index discharges with follow-up documented within seven days.','Care','#,0'),
 ('Readmission review','Observed no-return share','(EligibleDischarges-Readmissions)/EligibleDischarges','Eligible index discharges without an observed 30-day inpatient return.','Care','0.0%'),
 ('Medical spending','Inpatient share of medical paid','InpatientPaid/MedicalPaid','Inpatient net paid divided by all medical net paid.','Care','0.0%'),
 ('Inpatient cost drivers','Non-inpatient plan payments','MedicalPaid-InpatientPaid','Medical net paid excluding inpatient payments.','Care','$#,0.00'),
 ('Claims performance','Claims with payable lines','FinalClaims-Denied','Finalized claim headers with at least one non-denied line in this synthetic binary disposition model.','Care','#,0'),
 ('Analytics delivery','Completed deliverables','Delivered','Reporting deliverables counted by completion month.','Delivery','#,0')]
keys=list(catalog[0])
for item in extra:catalog.append(dict(zip(keys,item)))
# A row-level conditional expression keeps the population subset additive.
groups=defaultdict(list)
for m in catalog:groups[m['Page']].append(m)
for r in source['Care']:r['KidneyFailureMonths']=int(r['MemberMonths']) if r['Cohort']=='Kidney failure' else 0
def calc(m,sql=False):
 f=m['Formula on summed inputs']
 def term(x):
  k=x[0]
  if k=='KidneyFailureMonths':return "SUM(CASE WHEN Cohort='Kidney failure' THEN MemberMonths ELSE 0 END)" if sql else 'SUM(IF [Cohort] = "Kidney failure" THEN [MemberMonths] ELSE 0 END)'
  return 'SUM('+k+')' if sql else 'SUM(['+k+'])'
 z=f.split('/')
 a=re.sub('[A-Za-z]+',term,z[0])
 if len(z)==1:return a
 b=re.sub('[A-Za-z]+',term,z[1])
 return f'1.0 * ({a}) / NULLIF(({b}), 0)' if sql else f'IF ({b}) <> 0 THEN ({a}) / ({b}) END'
def col(parent,name,datatype='string',**attrs):
 return el(parent,'column',name='['+name+']',datatype=datatype,role='dimension' if datatype=='string' else 'measure',type='nominal' if datatype=='string' else 'quantitative',**attrs)
def format_code(m):
 f=m['Display format']
 return 'p0.0%' if '%' in f else 'c$#,##0.00' if '$' in f else 'n#,##0.00' if '.00' in f else 'n#,##0'
book=E.Element('workbook',{'original-version':'18.1','version':'18.1','source-platform':'win','source-build':'2025.1'})
ds=el(book,'datasources'); defs={}; dsid={}; metric_id={}
for t,data in source.items():
 dname='federated.'+t.lower()+'2025';dsid[t]=dname
 d=el(ds,'datasource',caption=t,inline='true',name=dname,version='18.1')
 conn=el(d,'connection',**{'class':'federated'})
 nc=el(el(conn,'named-connections'),'named-connection',caption=t,name='textscan.'+t.lower())
 el(nc,'connection',**{'class':'textscan','directory':'Data','filename':t+'.csv','password':'','server':''})
 rel=el(conn,'relation',connection='textscan.'+t.lower(),name=t+'.csv',table='['+t+'#csv]',type='table')
 cs=el(rel,'columns',character_set='UTF-8',header='yes',locale='en_US',separator=',')
 fields=[x for x in data[0] if x!='KidneyFailureMonths']
 for i,f in enumerate(fields): el(cs,'column',name=f,datatype='string' if f in ('Month','Panel','Cohort') else 'integer',ordinal=i)
 md=el(conn,'metadata-records')
 for i,f in enumerate(fields):
  typ='string' if f in ('Month','Panel','Cohort') else 'integer';c=el(md,'metadata-record',**{'class':'column'})
  for k,v in [('remote-name',f),('remote-type',129 if typ=='string' else 20),('local-name','['+f+']'),('parent-name','['+t+'.csv]'),('remote-alias',f),('ordinal',i),('local-type',typ),('aggregation','Count' if typ=='string' else 'Sum'),('contains-null','false')]:el(c,k).text=str(v)
 el(d,'aliases',enabled='yes');defs[t]={}
 for f in fields:defs[t][f]=col(d,f,'string' if f in ('Month','Panel','Cohort') else 'integer')
 for i,m in enumerate(catalog):
  if m['Table']!=t:continue
  k=f'Calculation_{1000+i}';metric_id[m['Measure']]=k
  c=col(d,k,'real',caption=m['Measure'],default_format=format_code(m));el(c,'calculation',**{'class':'tableau','formula':calc(m)});defs[t][k]=c
works=el(book,'worksheets');dash=el(book,'dashboards');windows=el(book,'windows',source_height=30)
def title_layout(p,txt,size=14,color='#173D49'):
 l=el(p,'layout-options');t=el(l,'title');f=el(t,'formatted-text');el(f,'run',fontname='Tableau Medium',fontsize=size,fontcolor=color).text=txt
def make_sheet(m,trend):
 t=m['Table']; dn=dsid[t]; metric=metric_id[m['Measure']];name=m['Measure'];ws=el(works,'worksheet',name=name)
 title_layout(ws,name);table=el(ws,'table');view=el(table,'view');el(el(view,'datasources'),'datasource',caption=t,name=dn)
 dep=el(view,'datasource-dependencies',datasource=dn)
 dims=['Month'] if trend else ['Panel']
 if t=='Care':dims+=['Cohort']
 elif trend:dims+=['Panel']
 for f in dims+[metric]:dep.append(copy.deepcopy(defs[t][f]))
 for f in dims:el(dep,'column-instance',column='['+f+']',derivation='None',name='[none:'+f+':nk]',pivot='key',type='nominal')
 inst='[usr:'+metric+':qk]';el(dep,'column-instance',column='['+metric+']',derivation='User',name=inst,pivot='key',type='quantitative')
 el(view,'aggregation',value='true')
 st=el(table,'style');rule=el(st,'style-rule',element='cell');el(rule,'format',attr='background-color',value='#FFFFFF')
 panes=el(table,'panes');pane=el(panes,'pane',selection_relaxation_option='selection-relaxation-allow');el(el(pane,'view'),'breakdown',value='auto')
 el(pane,'mark',**{'class':'Line' if trend else 'Bar'})
 enc=el(pane,'encodings')
 if len(dims)>1:el(enc,'color',column=f'[{dn}].[none:{dims[-1]}:nk]')
 if not trend:el(enc,'text',column=f'[{dn}].'+inst)
 y=el(table,'rows');x=el(table,'cols')
 if trend:y.text=f'[{dn}].'+inst;x.text=f'[{dn}].[none:Month:nk]'
 else:y.text=' / '.join(f'[{dn}].[none:{f}:nk]' for f in dims);x.text=f'[{dn}].'+inst
 simple(ws)
 w=el(windows,'window',**{'class':'worksheet','name':name,'hidden':'true'});simple(w)
 return name
def zone_style(p,bg,margin=8):
 s=el(p,'zone-style')
 for k,v in [('background-color',bg),('border-style','none'),('margin',margin)]:el(s,'format',attr=k,value=v)
def dashboard(name,subtitle,items):
 d=el(dash,'dashboard',name=name,enable_sort_zone_taborder='true');el(d,'style');el(d,'size',maxheight=850,maxwidth=1440,minheight=850,minwidth=1440,sizing_mode='fixed')
 root=el(el(d,'zones'),'zone',id=1,type_v2='layout-basic',x=0,y=0,w=100000,h=100000)
 zone_style(root,'#EAF1F2',0)
 def text_zone(i,txt,x,y,w,h,bg,fg,size):
  z=el(root,'zone',id=i,type_v2='text',x=x,y=y,w=w,h=h,is_floating='true')
  ft=el(z,'formatted-text');el(ft,'run',fontsize=size,fontname='Tableau Medium',fontcolor=fg).text=txt;zone_style(z,bg)
 text_zone(2,name,0,0,100000,9500,'#173D49','#FFFFFF',24)
 text_zone(3,subtitle,1200,10500,97600,10500,'#FFFFFF','#173D49',13)
 if not items:
  text_zone(4,'BUSINESS PURPOSE\nConnect kidney population reporting with care quality, claims, utilization and financial outcomes. Review partner-panel variation and identify drivers with clinical and operational teams.',1200,22500,97600,22000,'#FFFFFF','#173D49',18)
  text_zone(5,'HOW TO USE THIS WORKBOOK\nStart with attributed exposure, compare like cohorts, examine discharge outcomes and spending, then review analytics delivery commitments. Each tab contains four measures and a cohort or time breakdown.',1200,46500,97600,24000,'#FFFFFF','#173D49',17)
  text_zone(6,'DATA AND INTERPRETATION\nIllustrative 2025 data for three fictional partner panels and two kidney cohorts. Observed rates are unadjusted and use synthetic eligibility rules. Review denominator and claims maturity before interpreting differences.',1200,72500,97600,25500,'#FFFFFF','#173D49',15)
 else:
  for i,s in enumerate(items):
   z=el(root,'zone',id=i+4,name=s,x=1200+(i%2)*49100,y=22500+(i//2)*38000,w=48300,h=37000,is_floating='true');zone_style(z,'#FFFFFF')
 simple(d)
 window=el(windows,'window',**{'class':'dashboard','name':name,'maximized':'true'});vps=el(window,'viewpoints')
 for name in items:el(el(vps,'viewpoint',name=name),'zoom',type='entire-view')
 simple(window)
dashboard('Introduction','Kidney care performance | Integrated population health and partner reporting',[])
for page,metrics in groups.items():
 names=[make_sheet(m,i%2==1) for i,m in enumerate(metrics)]
 dashboard(page,metrics[0]['Cohort definition'],names)
# Put dashboard tabs first in window order.
all_windows=list(windows)
windows[:]=[w for w in all_windows if w.attrib['class']=='dashboard']+[w for w in all_windows if w.attrib['class']=='worksheet']
E.indent(book);twb=ROOT/'Kidney-Care-Tableau.twb';E.ElementTree(book).write(twb,encoding='utf-8',xml_declaration=True)
# Package relative CSVs with the workbook for portability.
with zipfile.ZipFile(ROOT/'Kidney-Care-Tableau.twbx','w',zipfile.ZIP_DEFLATED) as z:
 z.write(twb,twb.name)
 for t in source:z.write(ROOT/'Data'/f'{t}.csv',f'Data/{t}.csv')
# Independent SQL evaluation vs arithmetic at multiple filter grains.
db=sqlite3.connect(':memory:')
for t,rr in source.items():
 cols=[c for c in rr[0] if c!='KidneyFailureMonths']
 db.execute('CREATE TABLE '+t+' ('+', '.join(c+(' TEXT' if c in ('Month','Panel','Cohort') else ' INTEGER') for c in cols)+')')
 db.executemany('INSERT INTO '+t+' VALUES ('+','.join('?' for c in cols)+')',[[r[c] for c in cols] for r in rr])
checks=[]
for m in catalog:
 t=m['Table']; f=m['Formula on summed inputs'];name=m['Measure']
 for dims in [[],['Panel'],['Month']]+([['Cohort'],['Panel','Cohort']] if t=='Care' else []):
  select=(' ,'.join(dims)+', ' if dims else '')+calc(m,True)
  query='SELECT '+select+' FROM '+t+(' GROUP BY '+','.join(dims) if dims else '')
  for result in db.execute(query):
   subset=[r for r in source[t] if all(r[d]==v for d,v in zip(dims,result))]
   vals={k:sum(int(r[k]) for r in subset) for k in subset[0] if k not in ('Panel','Month','Cohort')}
   try:expected=eval(f,{'__builtins__':{}},vals)
   except ZeroDivisionError:expected=None
   actual=result[-1]
   assert (actual is None and expected is None) or math.isclose(actual,expected,rel_tol=1e-10)
   checks.append((name,'|'.join(dims) or 'Portfolio','|'.join(map(str,result[:-1])) or 'All',actual))
with (ROOT/'validation-results.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['Measure','Grain','Slice','SQL result']);w.writerows(checks)
with (ROOT/'tableau-kpi-dictionary.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=keys+['Tableau calculation']);w.writeheader()
 for m in catalog:w.writerow(dict(m,**{'Tableau calculation':calc(m)}))
(ROOT/'partner-review.sql').write_text('\n\n'.join('SELECT Panel,\n  '+',\n  '.join(calc(m,True)+' AS "'+m['Measure']+'"' for m in mm)+'\nFROM '+mm[0]['Table']+' GROUP BY Panel ORDER BY Panel;' for mm in groups.values())+'\n')
with zipfile.ZipFile(ROOT/'Kidney-Care-Tableau.twbx') as z:
 assert z.testzip() is None
 parsed=E.fromstring(z.read(twb.name));assert len(parsed.findall('./dashboards/dashboard'))==11 and len(parsed.findall('./worksheets/worksheet'))==40
 for rel in parsed.findall('.//named-connection/connection'):assert rel.get('directory')+'/'+rel.get('filename') in z.namelist()
 for zz in parsed.findall('./dashboards/dashboard/zones/zone/zone'):
  if zz.get('name'):assert zz.get('name') in [s.get('name') for s in parsed.findall('./worksheets/worksheet')]
print(f'Validated {len(catalog)} calculations and {len(checks)} independent SQL checks.')
