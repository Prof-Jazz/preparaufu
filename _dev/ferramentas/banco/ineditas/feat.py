import zipfile,glob,re
for f in sorted(glob.glob('src/*.docx')):
    z=zipfile.ZipFile(f);x=z.read('word/document.xml').decode()
    c={k:len(re.findall(p,x)) for k,p in [('numPr','<w:numPr>'),('drawing','<w:drawing>'),('anchor','<wp:anchor'),('txbx','txbxContent'),('altc','mc:AlternateContent'),('oMath','<m:oMath>'),('pict','<w:pict'),('ole','o:OLEObject'),('tbl','<w:tbl>'),('br','<w:br/>'),('pStyle','pStyle'),('tblStyle','tblStyle')]}
    media=[n for n in z.namelist() if n.startswith('word/media/')]
    ext={};[ext.__setitem__(n.rsplit('.',1)[-1],ext.get(n.rsplit('.',1)[-1],0)+1) for n in media]
    print(f[4:22],c,ext, round(sum(z.getinfo(n).file_size for n in media)/1e6,1),'MB')
