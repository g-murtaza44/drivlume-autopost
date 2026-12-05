"""Hashtag engine for Drivlume. make_tags(text) -> '#a #b ...' (max 15).
Mix: brand + model (what owners/dreamers search), 1-2 rivals, year tags, topic tags, broad reach tags, #drivlume.
Review tag performance monthly (RUNBOOK) and update BROAD / TOPIC lists here."""
import re
BRANDS = {  # keyword: (brand tags, rival tags)
 'porsche':(['#porsche','#porsche911','#porschelife'],['#ferrari','#mclaren']),
 'ferrari':(['#ferrari','#ferrarilovers'],['#lamborghini','#porsche']),
 'lamborghini':(['#lamborghini','#lambo'],['#ferrari','#mclaren']),
 'mclaren':(['#mclaren'],['#ferrari','#lamborghini']),
 'bugatti':(['#bugatti','#bugattichiron'],['#koenigsegg','#rimac']),
 'rimac':(['#rimac','#rimacnevera'],['#bugatti','#teslaplaid']),
 'koenigsegg':(['#koenigsegg'],['#bugatti','#pagani']),
 'pagani':(['#pagani'],['#koenigsegg','#bugatti']),
 'bmw':(['#bmw','#bmwm'],['#mercedesamg','#audisport']),
 'mercedes':(['#mercedes','#mercedesbenz','#amg'],['#bmw','#audi']),
 'audi':(['#audi','#audisport'],['#bmw','#mercedes']),
 'volkswagen':(['#volkswagen','#vw','#golfgti'],['#hondacivic','#toyota']),
 'toyota':(['#toyota','#gazooracing'],['#honda','#nissan']),
 'lexus':(['#lexus'],['#toyota','#mercedes']),
 'honda':(['#honda','#typer'],['#toyota','#nissan']),
 'acura':(['#acura','#hondaintegra'],['#honda','#lexus']),
 'nissan':(['#nissan','#nissangtr','#godzilla'],['#toyotasupra','#honda']),
 'mazda':(['#mazda','#miata'],['#toyota','#honda']),
 'subaru':(['#subaru','#wrx'],['#mitsubishi','#toyota']),
 'mitsubishi':(['#mitsubishi','#lancerevolution'],['#subaru','#wrx']),
 'hyundai':(['#hyundai','#hyundain'],['#kia','#toyota']),
 'kia':(['#kia','#kiaev'],['#hyundai','#tesla']),
 'genesis':(['#genesis','#genesismotors'],['#lexus','#mercedes']),
 'tesla':(['#tesla','#teslamodel3'],['#byd','#rivian']),
 'byd':(['#byd','#bydauto'],['#tesla','#xiaomi']),
 'zeekr':(['#zeekr','#chineseev'],['#byd','#tesla']),
 'yangwang':(['#yangwang','#byd','#yangwangu9'],['#bugatti','#rimac']),
 'xiaomi':(['#xiaomisu7','#xiaomi'],['#tesla','#porschetaycan']),
 'polestar':(['#polestar','#polestar2'],['#tesla','#volvo']),
 'ford':(['#ford','#fordmustang','#mustang'],['#chevrolet','#dodge']),
 'shelby':(['#shelby','#mustang'],['#corvette','#dodge']),
 'chevrolet':(['#chevrolet','#corvette'],['#fordmustang','#porsche']),
 'corvette':(['#corvette','#chevrolet'],['#fordmustang','#porsche']),
 'dodge':(['#dodge','#hellcat'],['#mustang','#camaro']),
 'jeep':(['#jeep'],['#landrover','#toyota']),
 'land rover':(['#landrover','#rangerover','#defender'],['#mercedesgclass','#toyota']),
 'rolls-royce':(['#rollsroyce'],['#bentley','#maybach']),
 'bentley':(['#bentley'],['#rollsroyce','#astonmartin']),
 'aston martin':(['#astonmartin'],['#ferrari','#bentley']),
 'lotus':(['#lotus','#lotuscars'],['#porsche','#alpine']),
 'lancia':(['#lancia','#lanciadelta','#rally'],['#audiquattro','#wrc']),
 'mini':(['#mini','#minicooper'],['#fiat500','#vw']),
 'delorean':(['#delorean','#backtothefuture'],['#80scars','#classiccars']),
 'suzuki':(['#suzuki'],['#toyota','#honda']),
 'volvo':(['#volvo'],['#bmw','#audi']),
}
TOPIC = [  # (regex on text, tags)
 (r'\b(ev|electric|battery|charging|kwh|range)\b',['#electriccar','#ev']),
 (r'record|fastest|nurburgring|nürburgring|top speed|km/h|mph',['#worldrecord','#topspeed']),
 (r'le mans|rally|wrc|f1\b|race|racing|dakar',['#motorsport','#racing']),
 (r'auction|sold for',['#carauction','#classiccars']),
 (r'hybrid',['#hybrid']),
 (r'v12|v10|v8|manual',['#enginesound','#manualgearbox'] ),
 (r'\b19[5-9]\d\b',['#classiccars','#carhistory']),
 (r'jdm|japan',['#jdm','#jdmcars']),
 (r'china|chinese',['#chinesecars']),
 (r'launch|reveal|debut|premiere|new\b',['#newcar','#carlaunch']),
]
MODELS = {'nsx':'#nsx','delta':'#lanciadelta','urus':'#urus','sf90':'#sf90','f8':'#ferrarif8','rs6':'#rs6','r8':'#audir8','e30':'#e30','ae86':'#ae86','rx-7':'#rx7','gt-r':'#gtr','skyline':'#skyline','evo':'#lancerevolution','wrx':'#wrx','ioniq':'#ioniq5n','elantra':'#elantran','a8':'#audia8','eqs':'#eqs','valkyrie':'#valkyrie','p1':'#mclarenp1','senna':'#mclarensenna','model s':'#models','cybertruck':'#cybertruck','boxster':'#boxster','cayman':'#cayman','taycan':'#taycan','911':'#porsche911','gt3':'#gt3rs','supra':'#supra','gt-r':'#gtr','gtr':'#gtr','mustang':'#mustang','corvette':'#corvette','civic':'#civictyper','integra':'#integra','golf':'#golfgti','gti':'#gti','m3':'#bmwm3','m4':'#bmwm4','m5':'#bmwm5','chiron':'#chiron','tourbillon':'#tourbillon','nevera':'#nevera','laferrari':'#laferrari','f40':'#f40','f50':'#f50','296':'#ferrari296','aventador':'#aventador','revuelto':'#revuelto','huracan':'#huracan','urus':'#urus','g-class':'#gwagon','defender':'#defender','model 3':'#model3','model y':'#modely','gt40':'#gt40','959':'#porsche959','917':'#porsche917','eqs':'#eqs','seal':'#bydseal','cr-v':'#crv','forester':'#forester','delta':'#lanciadelta'}
BROAD = ['#carsofinstagram','#carnews','#cars','#carculture','#supercars','#carlifestyle','#dreamcar']
def make_tags15(text, maxn=15):
    t = text.lower(); out = []
    def add(xs):
        for x in xs:
            if x not in out: out.append(x)
    brands = sorted([k for k in BRANDS if re.search(r'\b'+re.escape(k)+r'\b', t)], key=lambda k: t.find(k))
    for k in brands[:2]: add(BRANDS[k][0][:2])
    ms=[v for k,v in MODELS.items() if re.search(r'\b'+re.escape(k)+r'\b', t)]
    add(ms[:2])
    for k in brands[:1]: add(BRANDS[k][1])
    for y in sorted(set(re.findall(r'\b(202[5-9])\b', t))): add(['#'+y, f'#cars{y}'])
    n=0
    for rx, tg in TOPIC:
        if n<4 and re.search(rx, t): add(tg[:4-n]); n+=len(tg[:4-n])
    add(BROAD)
    out = out[:maxn-1]
    if '#drivlume' not in out: out.append('#drivlume')
    return ' '.join(out)

NICHE = {'jdm':'#jdm','ev':'#electriccar','classic':'#classiccars','hyper':'#hypercar','news':'#carnews'}
def make_tags(text, maxn=5):
    """Instagram caps hashtags at 5 per post (Dec 2025). Mix: brand, model or rival, niche, broad, #drivlume."""
    t=text.lower(); out=[]
    def add(x):
        if x and x not in out and len(out)<maxn-1: out.append(x)
    brands=sorted([k for k in BRANDS if re.search(r'\b'+re.escape(k)+r'\b',t)],key=lambda k:t.find(k))
    if brands: add(BRANDS[brands[0]][0][0])
    ms=[v for k,v in MODELS.items() if re.search(r'\b'+re.escape(k)+r'\b',t)]
    if ms: add(ms[0])
    elif brands: add(BRANDS[brands[0]][1][0])
    if re.search(r'\b(ev|electric|battery|charging|kwh)\b',t): add('#electriccar')
    elif re.search(r'\b19[5-9]\d\b',t) and not re.search(r'202[4-9]',t): add('#classiccars')
    elif re.search(r'jdm|japan|toyota|nissan|honda|mazda|subaru|mitsubishi',t): add('#jdm')
    elif re.search(r'hypercar|bugatti|koenigsegg|pagani|rimac|record|km/h|mph',t): add('#supercars')
    else: add('#carnews')
    add('#carsofinstagram')
    out.append('#drivlume')
    return ' '.join(out)
