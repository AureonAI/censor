import json, os, re
from http.server import BaseHTTPRequestHandler, HTTPServer

PASTA_ACERVO = "acervo"
from gate import (CitacaoAlegada, RegistroOficial, camada_fidelidade,
                  LIMIAR_FIDELIDADE, POLICY_ID)

def verificar(trecho, oficial):
    a = CitacaoAlegada("", "", trecho)
    o = RegistroOficial("", "", oficial, "acervo local nao autenticado")
    ok, motivo, score = camada_fidelidade(a, o)
    return ("REVISAR_ANCORAS" if ok else "NAO_COMPROVAVEL"), score, motivo

def carregar_acervo():
    ac={}; ip=os.path.join(PASTA_ACERVO,"indice.json")
    if not os.path.exists(ip): return ac
    for it in json.load(open(ip,encoding="utf-8")):
        p=os.path.join(PASTA_ACERVO,it["arquivo"])
        if os.path.exists(p): ac[it["num_registro"]]={"texto":open(p,encoding="utf-8").read()}
    return ac
ACERVO=carregar_acervo()

def analisar(minuta):
    res=[]; sent=re.split(r"(?<=[.;])\s+", minuta)
    for s in sent:
        for num in ACERVO:
            if num in s:
                e,sc,m=verificar(s.strip(), ACERVO[num]["texto"])
                res.append({"num":num,"trecho":s.strip(),"estado":e,"score":sc,"motivo":m,"policy_id":POLICY_ID,"limiar":LIMIAR_FIDELIDADE,"verificacao_completa":False})
    return res

PAGINA="""<!DOCTYPE html><html lang=pt-BR><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>CENSOR</title><style>body{font-family:Georgia,serif;max-width:820px;margin:40px auto;padding:0 20px;color:#1a1a1a;background:#faf8f4}h1{font-size:1.6em;border-bottom:2px solid #8a7050;padding-bottom:8px}.sub{color:#666;font-size:.9em;margin-top:-6px}textarea{width:100%;height:200px;font-size:1em;padding:12px;border:1px solid #bbb;border-radius:6px;box-sizing:border-box;font-family:Georgia,serif}button{background:#8a7050;color:#fff;border:0;padding:12px 28px;font-size:1em;border-radius:6px;cursor:pointer;margin-top:10px}button:hover{background:#6d5840}.card{border-left:5px solid #ccc;background:#fff;padding:14px 18px;margin:14px 0;border-radius:4px;box-shadow:0 1px 3px rgba(0,0,0,.08)}.CONFIRMADA{border-color:#2e7d32}.FABRICADA{border-color:#c62828}.NAO_COMPROVAVEL{border-color:#f9a825}.selo{font-weight:bold;font-size:.85em}.CONFIRMADA .selo{color:#2e7d32}.FABRICADA .selo{color:#c62828}.NAO_COMPROVAVEL .selo{color:#f9a825}.trecho{font-style:italic;color:#444;margin:6px 0}.motivo{font-size:.9em;color:#555}.vazio{color:#888;font-style:italic}</style></head><body><h1>CENSOR</h1><p class=sub>Triagem experimental de termos em acervo local. Não valida citações, identidade, cobertura ou interpretação jurídica. Revisão humana obrigatória.</p><textarea id=m placeholder="Cole a minuta com citacoes de acordaos do STJ..."></textarea><button onclick=ver()>Verificar citacoes</button><div id=r></div><script>
async function ver(){
 const m=document.getElementById("m").value,r=document.getElementById("r");
 r.textContent="Triagem em andamento...";
 try{
  const resp=await fetch("/analisar",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({minuta:m})});
  if(!resp.ok)throw Error("request");
  const d=await resp.json();r.textContent="";
  for(const x of d){
   const card=document.createElement("div");card.className="card";
   for(const value of [x.estado+" · "+x.num+" · score "+x.score,x.trecho,x.motivo]){
    const p=document.createElement("p");p.textContent=value;card.appendChild(p);
   }
   r.appendChild(card);
  }
  if(!d.length)r.textContent="Nenhum registro local reconhecido. Isso não valida a minuta.";
 }catch(e){r.textContent="Triagem indisponível. Nenhuma validação realizada.";}
}
</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_GET(self):
        self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8"); self.end_headers(); self.wfile.write(PAGINA.encode("utf-8"))
    def do_POST(self):
        try:
            if self.path != "/analisar" or self.headers.get_content_type() != "application/json":
                self.send_error(400); return
            n=int(self.headers.get("Content-Length",0))
            if not 0 < n <= 65536:
                self.send_error(413); return
            d=json.loads(self.rfile.read(n).decode("utf-8"))
            if not isinstance(d,dict) or set(d)!={"minuta"} or not isinstance(d["minuta"],str):
                self.send_error(400); return
        except (ValueError, UnicodeError):
            self.send_error(400); return
        b=json.dumps(analisar(d.get("minuta","")),ensure_ascii=False).encode("utf-8")
        self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8"); self.end_headers(); self.wfile.write(b)

if __name__=="__main__":
    print(f"Acervo: {len(ACERVO)} decisoes {list(ACERVO)}")
    print("No ar em http://localhost:8000  (feche a janela para parar)")
    HTTPServer(("127.0.0.1",8000),H).serve_forever()
