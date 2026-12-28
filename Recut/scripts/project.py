import os,json,sys
from pathlib import Path as P
from qgis.core import *
from qgis.PyQt.QtGui import QColor
from qgis.PyQt.QtCore import QSize
os.chdir(P(__file__).resolve().parents[1]/'gis')
app=QgsApplication([],False);app.initQgis()
p=QgsProject.instance();p.setCrs(QgsCoordinateReferenceSystem('EPSG:4326'))
p.setFileName(str(P('Vijayanagara.qgz').resolve()));p.setFilePathStorage(Qgis.FilePathType.Relative)
p.setTitle('Vijayanagara • Political geography, c. 1308–early 1600s')
p.setBackgroundColor(QColor('#143d48'))
def add(n,title,group=None,show=True):
 l=QgsVectorLayer(str(P(n+'.geojson').resolve()),title,'ogr');assert l.isValid()
 p.addMapLayer(l,False);(group or p.layerTreeRoot()).insertLayer(0,l).setItemVisibilityChecked(show)
 return l
r=QgsRasterLayer(str(P('relief.tif').resolve()),'Natural Earth • relief');assert r.isValid();p.addMapLayer(r)
land=add('shore','Land');land.setRenderer(QgsSingleSymbolRenderer(QgsFillSymbol.createSimple({'color':'#dcc9a3','outline_color':'#805b3c','outline_width':'.14'})))
r.setOpacity(.6);p.layerTreeRoot().findLayer(r.id()).setItemVisibilityChecked(False)
g=p.layerTreeRoot().insertGroup(0,'Political states • choose one')
layers=[]
for file in sorted(P('.').glob('era*.geojson'),reverse=True):
 features=json.loads(file.read_text(encoding='utf8'))['features']
 l=add(file.stem,file.stem[-2:]+'   '+features[0]['properties']['period'],g,file.stem=='era14')
 cats=[]
 for f in features:
  d=f['properties'];s=QgsFillSymbol.createSimple({'color':d['fill'],'outline_color':'#382b27','outline_style':'dash','outline_width':'0.24','style':dict(core='solid',chiefs='b_diagonal',temporary='f_diagonal',contested='diagonal_x',tribute='horizontal')[d['rule']]})
  s.setOpacity(.84);cats.append(QgsRendererCategory(d['id'],s,d['power']+' · '+d['rule']))
 l.setRenderer(QgsCategorizedSymbolRenderer('id',cats));layers.append(l)
g.setIsMutuallyExclusive(True,14)
riv=add('rivers','Natural Earth • rivers');riv.setRenderer(QgsSingleSymbolRenderer(QgsLineSymbol.createSimple({'line_color':'#176682','line_width':'0.42'})))
paths=add('routes','Campaigns, courts and trade • filter by name',None,False)
paths.setRenderer(QgsSingleSymbolRenderer(QgsLineSymbol.createSimple({'line_color':'#941d19','line_style':'dash','line_width':'.6'})))
places=add('places','Cities, forts and theatres')
places.setRenderer(QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple({'color':'#231b1b','outline_color':'#fcf2d3','size':'2.6'})))
st=QgsPalLayerSettings();st.fieldName='name';fmt=QgsTextFormat();fmt.setSize(9);buf=QgsTextBufferSettings();buf.setEnabled(True);buf.setSize(.85);buf.setColor(QColor('#fff2dc'));fmt.setBuffer(buf);st.setFormat(fmt);places.setLabeling(QgsVectorLayerSimpleLabeling(st));places.setLabelsEnabled(True)
x=QgsRectangle(71.3,7.2,88.3,23);p.viewSettings().setDefaultViewExtent(QgsReferencedRectangle(x,p.crs()))
assert p.write()
settings=QgsMapSettings();settings.setLayers([places,riv,layers[4],land]);settings.setBackgroundColor(QColor('#143d48'));settings.setExtent(x);settings.setOutputSize(QSize(1450,1500));settings.setDestinationCrs(p.crs())
job=QgsMapRendererParallelJob(settings);job.start();job.waitForFinished();job.renderedImage().save('Atlas.png')
p.clear();assert p.read(str(P('Vijayanagara.qgz').resolve()))
print(len(p.mapLayers()),[l.name() for l in p.mapLayers().values() if not l.isValid()])
print([l.name() for l in p.layerTreeRoot().checkedLayers()])
assert all(l.isValid() for l in p.mapLayers().values())