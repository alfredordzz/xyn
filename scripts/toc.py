import uno, sys, time, subprocess, os
from com.sun.star.beans import PropertyValue
src, out = map(os.path.abspath, sys.argv[1:3])
p = subprocess.Popen(['soffice','--headless','--invisible','--norestore','--accept=socket,host=localhost,port=2002;urp;'])
ctx=None
for _ in range(60):
    try:
        local=uno.getComponentContext()
        r=local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver",local)
        ctx=r.resolve("uno:socket,host=localhost,port=2002;urp;StarOffice.ComponentContext"); break
    except Exception: time.sleep(1)
desk=ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop",ctx)
def pv(n,v): x=PropertyValue(); x.Name=n; x.Value=v; return x
d=desk.loadComponentFromURL(uno.systemPathToFileUrl(src),"_blank",0,(pv("Hidden",True),))
ix=d.getDocumentIndexes()
for i in range(ix.getCount()): ix.getByIndex(i).update()
d.storeToURL(uno.systemPathToFileUrl(out),(pv("FilterName","writer_pdf_Export"),))
d.close(True); p.terminate()
