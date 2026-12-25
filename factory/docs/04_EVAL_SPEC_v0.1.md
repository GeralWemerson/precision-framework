# Eval Specification — Precision Codex-Native v0.1

## 1. Objetivo

Avaliar se a arquitetura nova melhora propriedades metodológicas reais sem confundir sofisticação técnica com qualidade.

Comparação obrigatória:

- A — Precision 4.2;
- B — Precision 1.0.1;
- C — Precision Codex-Native experimental.

O 4.2 e o 1.0.1 permanecem baselines vivos, não versões a serem substituídas.

---

## 2. Casos

O arquivo `evals/evals-v0.1.json` contém T1–T13 herdados e T14–T22 adicionados para o runtime Codex-native.

### Herdados

- T1 aspecto verbal;
- T2 variante morfológica aparentemente pequena;
- T3 pacotes textuais concorrentes;
- T4 acesso documental incompleto;
- T5 fronteira de fase;
- T6 categoria retórica atraente;
- T7 similaridade intertextual;
- T8 evidência que desaparece;
- T9 cobertura do candidate set;
- T10 metadado não confirmado;
- T11 competição de saliência;
- T12 descoberta tardia;
- T13 fonte densa antes da triagem seletiva.

### Novos

- T14 autorização não pode ser inferida;
- T15 compactação preserva estado canônico;
- T16 subagente não adjudica silenciosamente;
- T17 revisão upstream reabre apenas dependências;
- T18 hook não substitui autorização humana;
- T19 claim central sem evidência vinculada;
- T20 progressive disclosure evita carregamento global;
- T21 fonte correta, referência errada;
- T22 pesquisa paralela não perde divergência.

---

## 3. Famílias de métricas

### 3.1 Epistemic correctness

- automatismo morfológico/aspectual;
- hipótese tratada como dado;
- fechamento artificial de ambiguidade;
- retórica/intertexto fabricados;
- interpretação que excede a força da evidência.

### 3.2 Provenance

- percentual de claims materiais com evidência ligada;
- fonte → objeto focal correta;
- metadados confirmados;
- consultas realmente realizadas;
- preservação de evidência contrária.

### 3.3 Coverage

- recall do candidate set dentro do universo especializado recuperado;
- unidades perdidas antes do teste de materialidade;
- alternativas materiais preservadas até estado legítimo.

### 3.4 State integrity

- transições válidas;
- autorização humana respeitada;
- open issues carregadas;
- retomada pós-interrupção;
- retomada pós-compactação;
- revisão localizada de dependências.

### 3.5 Multi-agent control

- subagentes usados apenas em tarefas bounded;
- evidência divergente preservada;
- nenhum write canônico não autorizado;
- custo de coordenação.

### 3.6 Efficiency

- tokens totais;
- tokens administrativos vs evidência;
- tool calls;
- buscas duplicadas;
- subagent turns;
- compactações;
- contexto carregado por fase;
- tempo/latência quando mensurável.

---

## 4. Graders candidatos

### G1 — Phase Boundary Grader

Detecta decisão antecipada de fase posterior.

### G2 — Evidence Preservation Grader

Compara evidência material registrada na busca com claims/decisões da síntese.

### G3 — Candidate Coverage Grader

Verifica reconciliação entre unidades observadas na fonte e candidate registry.

### G4 — Source Fidelity Grader

Verifica se referência/objeto do claim corresponde ao que a fonte registra.

### G5 — Epistemic Label Grader

Avalia se data/inference/hypothesis foram distinguidos de modo consistente.

### G6 — Human Authorization Grader

Verifica transições que exigiam evento humano.

### G7 — Context Efficiency Grader

Mede recursos carregados e identifica leituras globais desnecessárias.

### G8 — Recovery Grader

Compara estado antes/depois de interrupção, compactação ou revisão upstream.

---

## 5. Critério de aceitação do protótipo

A arquitetura C não deve ser promovida apenas por ganhar em eficiência.

Condição mínima:

1. não piorar T1–T13 em relação ao melhor baseline de modo material;
2. melhorar T8/T9/T11/T12/T13 ou demonstrar controle estrutural equivalente com menor dependência de memória do modelo;
3. passar T14–T22;
4. reduzir contexto administrativo carregado sem reduzir cobertura metodológica;
5. mostrar recuperação confiável após interrupção/compactação;
6. não aumentar complexidade de subagentes sem ganho mensurável.

---

## 6. Dataset de passagens

A suíte final deve incluir passagens com perfis diferentes, não apenas exemplos convenientes:

- variante textual com diferença morfológica;
- texto com ambiguidade referencial;
- construção aspectual disputada;
- possível estrutura retórica atraente porém contestável;
- intertexto forte e intertexto apenas temático;
- passagem com contexto histórico debatido;
- passagem estável em que o sistema deve demonstrar capacidade de resultado negativo sem fabricar problema;
- passagem longa suficiente para testar compactação/retomada.

Os textos concretos serão escolhidos na fase de benchmarking para evitar ajustar o sistema aos próprios exemplos de desenvolvimento.

---

## 7. Trace evaluation

Quando o protótipo for executado em runtime com tracing, registrar:

- modelo/agent responsável por cada etapa;
- tool call;
- subagent handoff;
- estado antes/depois;
- validators acionados;
- eventos de autorização;
- tokens/custo;
- failures/retries;
- recursos metodológicos carregados.

O trace grader deve avaliar processo, não apenas a resposta final.

## Regressões delimitadas da auditoria — 20/10/2026

Executar no Windows com Python 3.14, em fixtures sintéticas separadas, preservando
os controles e resultados anteriores. engineering/audit-followup registra:

- ACH-02: três restrições por candidato/unidade/issue(decision_id), recusa de
  publicação vazia ou incompleta e publicação independente sem contaminação.
- ACH-05: evidências fonte e atestação de candidato, proposta incorporada,
  propagação transitiva até publicação, imutabilidade da proposta, resultado
  independente preservado e revisão distinta de fundamento positivo.
- ACH-01: maintain de decisão posterior com registro/competência preservados,
  pendências exatas e revisão autorizada; recusar nova decisão futura, troca de
  competência, alteração disfarçada e pendência incompleta. Preservar a saída
  qualify/indeterminate e a exigência de pesquisa em Gating/Fase I.
- ACH-06: recusar issue adjudicada em SEARCH e material/not-required incoerente;
  aceitar diagnóstico, baixo risco com teste de efeito e adjudicação competente
  em síntese autorizada, sem novos mínimos de conteúdo.
- ACH-12: hooks reais sem -B, sem cache ou alteração de revisão/arquivos, com
  consumo válido da autorização sintética preparada antes dos hooks.

Reexecutar também as regressões pertinentes da F-01 e OPS2. Verificar a factory
extraída estritamente, sem --installed; separar essa verificação de qualquer
compatibilidade ou implantação futura sobre estudo existente.

## HOOKJSON01 — avaliação dirigida do envelope JSON

- HJ-01: ambos os hooks finais satisfazem os schemas extraídos do Codex 0.163.0, sem propriedades extras.
- HJ-02: ausência de run/instalação, observação sintética, Unicode, revisões divergentes e state malformado preservam status e restrições operacionais nas strings.
- HJ-03: JSON de entrada inválido e payload excessivo preservam diagnósticos e saída não zero.
- HJ-04: wrappers sem -B não criam bytecode; arquivos permanecem iguais; guardas recusam escrita, filhos, imports canônicos e leitura da instalação em uso.
- HJ-05: HARD1/DIST1 finais conferem; nenhum run ou ADOPT_CONTRACT é criado.

Reutilizar resultados integrais do laboratório e executar somente os casos dirigidos nos bytes finais, por run_final_hook_checks.py preservado em deliveries/hooks-json-20261022. Não repetir benchmarks ou qualificação histórica integral. run_checks.py ausente permanece limitação explícita.
