import os,sqlite3,hashlib,hmac,secrets
from datetime import datetime,timezone
from pathlib import Path
from fastapi import FastAPI,Request,HTTPException
from fastapi.responses import HTMLResponse
ROOT=Path(__file__).parent
DB=ROOT/"analytics.db"
PUB=os.getenv("ADSENSE_PUBLISHER_ID","ca-pub-REPLACE_ME")
PASS=os.getenv("ADMIN_PASSWORD","CHANGE_ME")
SECRET=os.getenv("ADMIN_TOKEN_SECRET",secrets.token_hex(32))
app=FastAPI()
def page(n): return (ROOT/n).read_text().replace("ca-pub-REPLACE_ME",PUB).replace("pub-REPLACE_ME",PUB.removeprefix("ca-"))
def db():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
 c.execute("CREATE TABLE IF NOT EXISTS visits(id INTEGER PRIMARY KEY,ts TEXT,day TEXT,path TEXT,visitor TEXT,referrer TEXT)")
 c.commit(); return c
def token(): return hmac.new(SECRET.encode(),PASS.encode(),hashlib.sha256).hexdigest()
@app.get("/",response_class=HTMLResponse)
async def home(): return HTMLResponse(page("index.html"))
@app.get("/newspapers.html",response_class=HTMLResponse)
async def newspapers(): return HTMLResponse(page("newspapers.html"))
@app.get("/admin.html",response_class=HTMLResponse)
async def admin(): return HTMLResponse(page("admin.html"))
@app.get("/privacy.html",response_class=HTMLResponse)
async def privacy(): return HTMLResponse(page("privacy.html"))
@app.get("/terms.html",response_class=HTMLResponse)
async def terms(): return HTMLResponse(page("terms.html"))
@app.get("/ads.txt",response_class=HTMLResponse)
async def ads(): return HTMLResponse("google.com, "+PUB.removeprefix("ca-")+", DIRECT, f08c47fec0942fa0\n",media_type="text/plain")
@app.post("/api/visit")
async def visit(r:Request):
 d=datetime.now(timezone.utc).strftime("%Y-%m-%d"); ip=r.headers.get("x-forwarded-for",r.client.host if r.client else ""); ua=r.headers.get("user-agent","")
 v=hashlib.sha256((ip+"|"+ua+"|"+d+"|"+SECRET).encode()).hexdigest()[:32]
 try:b=await r.json()
 except:b={}
 c=db(); c.execute("INSERT INTO visits(ts,day,path,visitor,referrer) VALUES(?,?,?,?,?)",(datetime.now(timezone.utc).isoformat(),d,str(b.get("path","/"))[:300],v,str(b.get("referrer",""))[:500])); c.commit(); c.close()
 return {"ok":True}
@app.post("/api/admin/login")
async def login(r:Request):
 b=await r.json()
 if not hmac.compare_digest(str(b.get("password","")),PASS): raise HTTPException(401)
 return {"token":token()}
@app.get("/api/admin/stats")
async def stats(r:Request):
 if not hmac.compare_digest(r.headers.get("Authorization","").replace("Bearer ",""),token()): raise HTTPException(401)
 c=db()
 total=c.execute("SELECT COUNT(*) n FROM visits").fetchone()["n"]
 today=c.execute("SELECT COUNT(*) n FROM visits WHERE day=date('now')").fetchone()["n"]
 unique=c.execute("SELECT COUNT(DISTINCT visitor) n FROM visits WHERE day=date('now')").fetchone()["n"]
 days=c.execute("SELECT day,COUNT(*) views,COUNT(DISTINCT visitor) unique_visitors FROM visits GROUP BY day ORDER BY day DESC LIMIT 30").fetchall()
 pages=c.execute("SELECT path,COUNT(*) views FROM visits GROUP BY path ORDER BY views DESC LIMIT 20").fetchall(); c.close()
 return {"total":total,"today":today,"unique":unique,"days":[dict(x) for x in days],"pages":[dict(x) for x in pages],"adsense":PUB}
@app.get("/health")
async def health(): return {"ok":True,"app":"The Daily Wire"}
