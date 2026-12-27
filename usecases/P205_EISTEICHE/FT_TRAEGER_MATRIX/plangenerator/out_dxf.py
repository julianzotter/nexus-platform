"""DXF R2018: Modellbereich 1:1 in mm je Ansicht, Papierbereich A2 mit massstaeblichen Ansichtsfenstern, echte DIMENSION-Objekte. PDF aus dem Papierbereich."""
from __future__ import annotations
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA
from ezdxf.fonts import fonts
from ezdxf.addons.drawing import RenderContext, Frontend, layout as dl, config as dc
from ezdxf.addons.drawing.pymupdf import PyMuPdfBackend
RGB={200:(153,26,199),96:(0,115,61),30:(217,102,0)}
def styles(doc,lay,scales):
    doc.units=4; doc.header['$PSLTSCALE']=1; doc.header['$LTSCALE']=1
    doc.styles.add('FT',font='arial.ttf')
    doc.linetypes.add('FT_LANG',[12,9,-3]); doc.linetypes.add('FT_KURZ',[3.4,2.2,-1.2])
    for n,(c,w) in lay.items(): l=doc.layers.add('FT_'+n,color=c,lineweight=int(w*100) if w else 0)
    for s in scales:
        d=doc.dimstyles.new(f'FT_{s}'); a=d.dxf; a.dimtxsty='FT'; a.dimscale=s; a.dimtxt=1.8; a.dimlfac=.1; a.dimtsz=.75; a.dimdec=1; a.dimzin=8; a.dimdsep=44; a.dimse1=1; a.dimse2=1; a.dimtad=1; a.dimgap=.45; a.dimdle=.9; a.dimclrd=7; a.dimclrt=7; a.dimtih=0; a.dimtoh=0; a.dimtix=1; a.dimtmove=2
def write(sc,dxf,pdf,fmt,lay,meta):
    doc=ezdxf.new('R2018',setup=True); V=sc.views; styles(doc,lay,sorted({v.s for v in V.values()})); msp=doc.modelspace()
    off={n:-6000*i for i,n in enumerate(V)}; psp=doc.layouts.new('A2_FT-Traeger'); psp.page_setup(size=(594,420),margins=(0,0,0,0),units='mm')
    if 'Layout1' in doc.layouts.names(): doc.layouts.delete('Layout1')
    F=fonts.make_font('LiberationSans-Regular.ttf',1.0)
    valid={0,5,9,13,15,18,20,25,30,35,40,50,53,60,70,80,90,100}
    def T(i):
        v=V.get(i['v'])
        return (psp,1,lambda p:(p[0],p[1])) if v is None else (msp,v.s,lambda p:((p[0]-v.px)*v.s,(p[1]-v.py)*v.s+off[v.name]))
    def att(i,s,w=None):
        a={'layer':'FT_'+i['lay']}; w=i.get('w') if w is None else w
        if w: k=min(valid,key=lambda q:abs(q-w*100)); a['lineweight']=k
        if i.get('dash'): a['linetype']='FT_LANG' if i['dash']=='lang' else 'FT_KURZ'; a['ltscale']=1
        return a
    def text(sp,s,f,c,t,h,lay_,al='l',rot=0,maxw=None):
        W=F.text_width(t)*h*1.0; wf=min(1.0,maxw/W) if maxw and W else 1.0
        e=sp.add_text(t,height=h*s,dxfattribs={'layer':'FT_'+lay_,'style':'FT','rotation':rot,'width':max(.5,wf)}); e.set_placement(f(c),align={'l':TA.LEFT,'c':TA.CENTER,'r':TA.RIGHT}[al])
    order={'FUELLUNG':0,'RASTER':1}
    for i in sorted(sc.it,key=lambda q:order.get(q['lay'],2)):
        sp,s,f=T(i); k=i['k']
        if i['lay']=='FUELLUNG':
            h=sp.add_hatch(dxfattribs={'layer':'FT_FUELLUNG'}); h.paths.add_polyline_path([f(p) for p in i['p']],is_closed=True); h.rgb=(255,255,255) if i['fill']=='weiss' else (224,232,235)
        elif k in('line','rect','poly'): sp.add_lwpolyline([f(p) for p in i['p']],close=k=='rect' or (k=='poly' and bool(i.get('closed'))),dxfattribs=att(i,s))
        elif k=='circ':
            if i['fill']: h=sp.add_hatch(color=256,dxfattribs={'layer':'FT_'+i['lay']}); e=h.paths.add_edge_path(); e.add_arc(f(i['c']),i['r']*s,0,360)
            else: sp.add_circle(f(i['c']),i['r']*s,dxfattribs=att(i,s))
        elif k=='pos': sp.add_circle(f(i['c']),i['r']*s,dxfattribs=att(i,s,.25)); text(sp,s,f,(i['c'][0],i['c'][1]-.85),i['t'],2.2,i['lay'],'c',0,i['r']*1.6)
        elif k=='text' and i['t']: text(sp,s,f,i['c'],i['t'],i['h']*1.05,i['lay'],i['al'],i['rot'],i['maxw'])
        elif k=='dim':
            a,b,y=i['a'],i['b'],i['y']; P=(lambda u:(y,u)) if i['vert'] else (lambda u:(u,y)); w=b-a; ov={'dimtxt':1.8 if w>(6 if i['vert'] else 3.3) else 1.25}
            t=i['t'].replace('.',',') if i['t'] else '<>'
            d=sp.add_linear_dim(base=f(P(a)),p1=f(P(a)),p2=f(P(b)),angle=90 if i['vert'] else 0,dimstyle=f'FT_{s}',override=ov,text=t,dxfattribs={'layer':'FT_MASS'}); d.render()
    for v in V.values():
        x0,y0,x1,y1=v.rect; c=((x0+x1)/2,(y0+y1)/2); vp=psp.add_viewport(center=c,size=(x1-x0,y1-y0),view_center_point=((c[0]-v.px)*v.s,(c[1]-v.py)*v.s+off[v.name]),view_height=(y1-y0)*v.s,status=2,dxfattribs={'layer':'Defpoints'})
    doc.saveas(dxf); topdf(dxf,pdf,meta)
def topdf(dxf,pdf,meta):
    from ezdxf.addons.drawing import pipeline as pl
    for c in vars(pl).values():
        if isinstance(c,type) and 'get_vp_ltype_scale' in vars(c): c.get_vp_ltype_scale=lambda self:1.0      # Papierlaenge der Strichmuster (PSLTSCALE=1)
    doc=ezdxf.readfile(dxf); au=doc.audit(); print('AUDIT',len(au.errors),len(au.fixes)); doc.styles.get('FT').dxf.font='LiberationSans-Regular.ttf'; psp=doc.layouts.get('A2_FT-Traeger'); be=PyMuPdfBackend()
    cfg=dc.Configuration(background_policy=dc.BackgroundPolicy.WHITE,color_policy=dc.ColorPolicy.COLOR,lineweight_policy=dc.LineweightPolicy.ABSOLUTE,lineweight_scaling=1,min_lineweight=.1)
    Frontend(RenderContext(doc),be,config=cfg).draw_layout(psp)
    page=dl.Page(594,420,dl.Units.mm,margins=dl.Margins.all(0)); b=be.get_pdf_bytes(page,settings=dl.Settings(fit_page=False,scale=1),render_box=__import__('ezdxf').math.BoundingBox2d([(0,0),(594,420)])); import pymupdf as mu; src=mu.open(stream=b,filetype='pdf'); out=mu.open(); r=mu.Rect(0,0,594*72/25.4,420*72/25.4); pg=out.new_page(width=r.width,height=r.height); pg.show_pdf_page(r,src,0,keep_proportion=False); out.set_metadata({'title':meta['titel'],'author':'ID06','subject':'VORABZUG'}); out.save(pdf,garbage=4,deflate=True)
