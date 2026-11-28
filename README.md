# CENSOR

> **Candidato experimental — NO-GO para uso jurídico profissional ou alegações de eficácia.** O resultado histórico abaixo não mede este runtime. A política fixa 0,80 é uma escolha provisória, não uma calibração nova. A interface web apenas tria âncoras em acervo local não autenticado; não verifica integralmente uma citação. O gate retorna apenas REVISAR ou RECUSADA. O estado anterior ACEITA foi removido de propósito (mudança incompatível); recibos exigem revisão humana e nunca autorizam uso jurídico. Revisão humana obrigatória.

**Verificador de citações jurídicas para saída de IA.** Confere cada citação de um
texto contra o inteiro teor oficial do tribunal e devolve um veredito auditável:
confirmada, fabricada ou não-comprovável — com o motivo.

Advogados já foram sancionados por citar jurisprudência que uma IA inventou. Os
geradores de texto jurídico não verificam a própria saída. O CENSOR verifica a
saída de qualquer um deles.

---

## O que ele faz

Dada uma citação (número de processo + trecho alegado), o CENSOR baixa o inteiro
teor oficial da decisão direto do tribunal e aplica quatro camadas *fail-closed*:

| Camada | Pergunta | Recusa quando |
|---|---|---|
| Exata | o processo e o relator existem? | identificadores divergem da fonte oficial |
| Fidelidade | o trecho é fiel ao acórdão? | termos de conteúdo ausentes do inteiro teor |
| Polaridade | o resultado citado é o real? | decisão foi "desprovido" e a citação diz "provido" |
| Numérica | valores e datas conferem? | valor ou data não constam do oficial |

Se qualquer camada falha, a citação é recusada **com o motivo explícito**. O sistema
não se autocertifica: ele aponta a fonte, não afirma correção.

Fonte primária, oficial e gratuita (STJ). Sem dependência de serviço pago para
verificar.

---

## Resultado histórico (baseline anterior; não transferível)

Avaliação com pré-registro (critério de sucesso e falsificador declarados antes de
rodar), limiar calibrado em conjunto separado do de teste:

| Métrica | Valor |
|---|---|
| Casos de teste | 104 |
| Acurácia | **99,0%** (IC 95% Wilson: 94,8% – 99,8%) |
| Falso-positivo (aprovar fabricação) | **0,0%** em 71 fraudes |
| Falso-negativo (recusar citação fiel) | 3,0% |
| Limiar | 0,80 (fixado na calibração) |

O procedimento anterior permanece no histórico Git. Nesta revisão, a avaliação recusa partições com documentos compartilhados ou menos de dois documentos em cada lado. O acervo original de três decisões não basta; o código mede somente a triagem lexical, não o gate integral.

Executar quando houver acervo adequado:

```bash
python gerar_conjunto.py   # gera o conjunto a partir do acervo
python avaliar.py          # calibra e mede, reporta contra o pré-registro
```

### Limitações declaradas

Honestidade é requisito, não cortesia. Este resultado **não** autoriza generalização:

- Casos derivados de **3 acórdãos do STJ**, mesma matéria. As amostras são
  **correlacionadas**; o intervalo de confiança acima é otimista.
- As fraudes testadas são **mecânicas** (enxerto de valor, enxerto de autoridade,
  inversão de verbo de resultado). Fraude semanticamente sofisticada — atribuir ao
  acórdão uma tese que ele rejeitou, sem inverter verbo algum — **não foi testada**.
- Apenas 5 dos 104 casos testam inversão de polaridade. A defesa mais importante
  juridicamente tem a medição mais fraca.
- O limiar 0,80 está num ponto instável: em 0,70 o falso-positivo sobe a 31%.
- Um só tribunal. STF e TST têm estrutura de acórdão diferente e não foram testados.

---

## Estágio real

**TRL do candidato não requalificado; baseline experimental.** Prova de conceito com mecanismo medido. **Nenhum terceiro externo
avaliou o sistema.** Enquanto isso não acontecer, é uma prova de conceito, não um
produto — e nenhum número aqui substitui essa validação.

---

## Como rodar

```bash
pip install pypdf
python teste_stj_hc_1094270.py   # suite do gate: 6/6 + 3/3
python teste_fraude.py           # teste de fraude do extrator
python servico_censor.py         # serviço web local em http://localhost:8000
```

O acervo de decisões não é distribuído (conteúdo de terceiro). `montar_acervo.py`
o baixa da fonte oficial.

> Nota de acesso: o portal do STJ responde a IPs residenciais brasileiros e recusa
> requisições de datacenter (403). O acervo é montado localmente, por isso.

---

## Arquitetura

- `gate.py` — núcleo das quatro camadas
- `c7.py` — extrator de citações de texto corrido (agnóstico ao gerador)
- `servico_censor.py` — triagem lexical local, sem selo de confirmação
- `EVIDENCE.md` / `ADVERSARIAL_LOG.md` / `PRIMITIVE.md` — o que foi provado, os
  ataques que venceram e o que foi corrigido, e o núcleo irredutível

## Licença

MIT.

## Evidência literal experimental (política v2)
O gate registra a localização de trecho contíguo exato no texto fornecido, sem normalização: LOCALIZADO_LITERAL (uma ocorrência, offsets Unicode [início,fim)), MULTIPLAS_OCORRENCIAS, NAO_LOCALIZADO ou NAO_AVALIADO. O hash do recibo identifica o texto fornecido em UTF-8, não o PDF original nem a autenticidade do tribunal. O estado literal é independente das outras camadas e não autoriza aprovação; mesmo uma citação literal pode reproduzir argumento rejeitado. A triagem lexical continua útil para localizar candidatos de revisão, não para provar a tese. O serviço web segue limitado à triagem. Os testes de regressão históricos agora retornam código não-zero em falha; dados sintéticos, não validação jurídica. Não migrar consumidores automaticamente.
