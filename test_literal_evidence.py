import hashlib
import unittest
from itertools import product
from gate import CitacaoAlegada, RegistroOficial, Decisao, gate_fail_closed, localizar_literal

class LiteralEvidence(unittest.TestCase):
    def receipt(self, quote, text):
        return gate_fail_closed(CitacaoAlegada("fixture-01","Ficticio",quote),
                                RegistroOficial("fixture-01","Ficticio",text,"synthetic"))
    def test_unicode_and_exact_hash(self):
        text="⚖️ início\nA cláusula é válida.\nfim"
        quote="A cláusula é válida."
        r=self.receipt(quote,text)
        self.assertEqual(r.literal_state,"LOCALIZADO_LITERAL")
        a,b=r.literal_span
        self.assertEqual(text[a:b],quote)
        self.assertEqual(r.hash_registro_oficial,hashlib.sha256(text.encode("utf-8")).hexdigest())
        self.assertFalse(r.release_authorized)
        self.assertTrue(r.review_required)
    def test_ambiguity_and_no_normalization(self):
        self.assertEqual(localizar_literal("aa","aaa"),("MULTIPLAS_OCORRENCIAS",None))
        self.assertEqual(localizar_literal("é","e\u0301"),("NAO_LOCALIZADO",None))
        self.assertEqual(localizar_literal("A b","A\nb"),("NAO_LOCALIZADO",None))
        self.assertEqual(localizar_literal(" ","a b"),("NAO_AVALIADO",None))
    def test_exhaustive_small_strings_against_slicing(self):
        words=["".join(s) for n in range(1,5) for s in product("ab",repeat=n)]
        quotes=["".join(s) for n in range(1,4) for s in product("ab",repeat=n)]
        for text in words:
            for q in quotes:
                starts=[i for i in range(len(text)) if text[i:i+len(q)]==q]
                want=("NAO_LOCALIZADO",None) if not starts else (
                    ("LOCALIZADO_LITERAL",(starts[0],starts[0]+len(q))) if len(starts)==1 else
                    ("MULTIPLAS_OCORRENCIAS",None))
                self.assertEqual(localizar_literal(q,text),want)
    def test_red_team_literal_in_rejected_argument(self):
        # A literal quotation can accurately reproduce an argument the court rejected.
        quote="A empresa deve indenizar o consumidor."
        text="A parte alegou: "+quote+" O tribunal rejeitou essa tese."
        r=self.receipt(quote,text)
        self.assertEqual(r.literal_state,"LOCALIZADO_LITERAL")
        self.assertEqual(r.decisao,Decisao.REVISAR)
        self.assertFalse(r.release_authorized)
    def test_no_acceptance_enum(self):
        self.assertEqual({d.value for d in Decisao},{"revisar","recusada"})
        r=gate_fail_closed(CitacaoAlegada("fixture-01","Ficticio","texto"),None)
        self.assertFalse(r.release_authorized)
        self.assertTrue(r.review_required)
        self.assertEqual(r.literal_state,"NAO_AVALIADO")

if __name__=="__main__": unittest.main()
