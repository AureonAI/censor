import unittest
from unittest.mock import patch
from dataclasses import replace
from gate import (CitacaoAlegada, RegistroOficial, Decisao, gate_fail_closed,
                  camada_fidelidade, LIMIAR_FIDELIDADE, POLICY_ID)
import avaliar
import servico_censor as web
import fidelidade_ancoras as adapter

class Contract(unittest.TestCase):
    def setUp(self):
        self.text="contrato documento fundamento pagamento"
        self.o=RegistroOficial("fixture-001","Relator Ficticio",self.text,"synthetic")
    def claim(self,text):
        return CitacaoAlegada("fixture-001","Relator Ficticio",text)
    def test_boundary_shared(self):
        self.assertEqual(LIMIAR_FIDELIDADE,0.8)
        for text,accepted in [("contrato documento fundamento ausente",False),
                              ("contrato documento fundamento pagamento ausente",True)]:
            a=self.claim(text)
            r=gate_fail_closed(a,self.o)
            self.assertEqual(r.camada_fidelidade_ok,accepted)
            self.assertEqual(r.policy_id,POLICY_ID)
            self.assertEqual(r.limiar_fidelidade,LIMIAR_FIDELIDADE)
            self.assertEqual(avaliar.prever(text,self.text,LIMIAR_FIDELIDADE)=="CONFIRMADA",accepted)
            self.assertEqual(web.verificar(text,self.text)[0]=="REVISAR_ANCORAS",accepted)
            self.assertEqual(adapter.verificar_fidelidade(text,self.text)[0]=="REVISAR_ANCORAS",accepted)
    def test_missing_metadata_and_partial_deny(self):
        for a,o in [(replace(self.claim(self.text),relator=""),replace(self.o,relator="")),
                    (replace(self.claim(self.text),tipo_decisao="acordao"),self.o),
                    (self.claim(self.text),replace(self.o,cobertura_completa=False))]:
            self.assertEqual(gate_fail_closed(a,o).decisao,Decisao.RECUSADA)
    def test_no_default_candidate_storage(self):
        with patch("gate._registrar_candidato") as write:
            gate_fail_closed(self.claim("contrato documento fundamento ausente"),self.o)
            write.assert_not_called()
    def test_shared_source_rejected(self):
        def partition(ids): return [{"num":i} for i in ids]
        conj={"calibracao":partition(["a","b"]),"teste":partition(["c","d"])}
        acervo={"a":"first","b":"second","c":"third","d":"fourth"}
        avaliar.verificar_separacao(conj,acervo)
        with self.assertRaises(ValueError):
            avaliar.verificar_separacao(conj,{**acervo,"d":"first"})
        with self.assertRaises(ValueError):
            avaliar.verificar_separacao({**conj,"teste":partition(["a","d"])},acervo)
        with self.assertRaises(ValueError):
            avaliar.verificar_separacao({**conj,"teste":partition(["c"])},acervo)
    def test_web_no_confirmation_and_no_html_sink(self):
        with patch.object(web,"ACERVO",{"123":{"texto":self.text}}):
            r=web.analisar("123 "+self.text)[0]
            self.assertEqual(r["estado"],"REVISAR_ANCORAS")
            self.assertFalse(r["verificacao_completa"])
        self.assertNotIn("innerHTML",web.PAGINA)
        self.assertIn("textContent",web.PAGINA)
    def test_red_team_word_order_not_meaning(self):
        o=RegistroOficial("fixture-001","Relator Ficticio","empresa deve indenizar consumidor","synthetic")
        r=gate_fail_closed(self.claim("consumidor deve indenizar empresa"),o)
        self.assertEqual(r.decisao,Decisao.REVISAR)
        self.assertFalse(r.release_authorized)
        self.assertEqual(r.literal_state,"NAO_LOCALIZADO")
        self.assertIn("revisão humana",r.motivo)
    def test_invalid_threshold(self):
        for value in [True,0,1.1,float("nan")]:
            with self.assertRaises(ValueError):
                camada_fidelidade(self.claim(self.text),self.o,value)

if __name__=="__main__": unittest.main()
