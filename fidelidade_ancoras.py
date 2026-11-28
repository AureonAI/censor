"""
CENSOR -- camada de fidelidade por ANCORAS + POLARIDADE (v3, soberana).
Fonte oficial: inteiro teor do STJ, direto, gratuito, sem agregador.
Aceita parafrase fiel (o que uma IA generativa produz) e barra fabricacao.
Tres estados: CONFIRMADA / FABRICADA / NAO_COMPROVAVEL.
"""
import io, re, urllib.parse, urllib.request

BASE_ITA = "https://processo.stj.jus.br/SCON/GetInteiroTeorDoAcordao"
STOPWORDS = set("a o e de da do das dos que em no na nos nas um uma para por com sao ser foi como mais mas ou se ao aos pela pelo entre sobre sua seu suas seus este esta isso aquele qual quais tem ha nao sim".split())
POLARIDADE = [("deu provimento","negou provimento"),("provido","desprovido"),("configurado","afastado"),("procedente","improcedente"),("deferiu","indeferiu"),("conhecido","nao conhecido")]

def url_inteiro_teor(num, data):
    d = str(data).strip()
    if "-" in d and len(d)==10:
        a,m,dia = d.split("-"); d = f"{dia}/{m}/{a}"
    return f"{BASE_ITA}?num_registro={num}&dt_publicacao={urllib.parse.quote(d, safe='')}"

def baixar_inteiro_teor(num, data):
    from pypdf import PdfReader
    try:
        req = urllib.request.Request(url_inteiro_teor(num,data), headers={"User-Agent":"Mozilla/5.0"})
        b = urllib.request.urlopen(req, timeout=60).read()
        if b[:4]!=b"%PDF": return ""
        return "".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(b)).pages)
    except Exception:
        return ""

from gate import CitacaoAlegada, RegistroOficial, camada_fidelidade, LIMIAR_FIDELIDADE

def verificar_fidelidade(trecho_citado, texto_oficial, limiar_ancora=LIMIAR_FIDELIDADE):
    ok, motivo, score = camada_fidelidade(CitacaoAlegada("", "", trecho_citado),
        RegistroOficial("", "", texto_oficial, "texto fornecido"), limiar_ancora)
    return ("REVISAR_ANCORAS" if ok else "NAO_COMPROVAVEL"), score, motivo
