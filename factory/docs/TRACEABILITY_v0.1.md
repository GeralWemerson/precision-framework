# Rastreabilidade inicial — legados → Constituição Codex-Native

## Regra

Este arquivo não descreve migração de versões. Ele registra **proveniência metodológica**: quais partes dos protocolos legados deram origem aos IDs normativos do novo sistema.

| Domínio legado | IDs Codex-Native principais | Tratamento |
|---|---|---|
| Persona / Pacto de Riqueza | OUT-001..004 | preservar e testar por qualidade |
| Travas científicas universais | EPI-001..007, LNG-002..005, RHE-004, INT-002 | deduplicar e manter alta saliência seletiva |
| BUSCA × SÍNTESE | RSR-001..003, AUT-001..004 | preservar + formalizar em state machine |
| Fidelidade fonte→referência→afirmação | RSR-004..008 | preservar + promover a registries/validators |
| Autorização entre fases | AUT-001..004 | preservar como gate humano real |
| Persistência / checkpoint | PST-001..004 | substituir memória conversacional exclusiva por estado durável |
| Gating | GAT-001..006 | preservar como contrato de fase |
| Fase I | TXT-001..012 | preservar julgamento; automatizar cobertura/reconciliação |
| Fase II | LNG-001..009 | preservar como julgamento disciplinar |
| Fase III | RHE-001..006 | preservar; não automatizar classificação retórica |
| Fase IV | INT-001..007 | preservar; não usar score automático de intenção |
| Fase V | SYN-001..007 | preservar + claim/dependency registry |
| Fase VI | AUD-001..004 | preservar + possível auditor independente |
| Anexos B/C de fontes | RSR-004..007 | converter de lista estática para política funcional, mantendo referências úteis como descoberta |
| State machine QA 1.0.1 | RT-001, ST-001..010 | promover conceito a runtime, mas com estado composicional |
| Schemas QA 1.0.1 | RT-001..003 | expandir em schemas por domínio |
| Scripts QA 1.0.1 | RT-003 | transformar parte em validators runtime |
| T1–T10 | evals T1–T10 | promover a regressões executáveis |
| T11–T13 | evals T11–T13 | promover a regressões de cobertura/saliência |
| Proibição de scripts runtime no 1.0.1 | — | não herdar; era decisão de portabilidade |
| Proibição de agente auxiliar no 1.0.1 | RT-004 | não herdar; permitir seletivamente |
| Runtime chat-native obrigatório | RT-001..006 | não herdar; Codex-native assume filesystem/capabilities quando disponíveis |

## Distribuição das superfícies — revisão contratual 0.3.3

OUT-001/002/004 e PST-004 mantêm profundidade, estrutura explicativa, ergonomia e retomada. A ambiguidade entre “renderizar síntese”, publicar e responder foi corrigida no `output-contract.md`, com chamada alinhada no `SKILL.md` e remissões mínimas na Constituição e no State/DAG. Estado canônico, publicação analítica e handoff conversacional deixam de ser funções intercambiáveis. Uma publicação completa, corrente e elegível satisfaz a exposição integral; a interação orienta a próxima decisão, admitindo explicação extensa necessária. Sem essa publicação, a interação pode conservar a análise integral. Não há limite de palavras nem redução do conteúdo acadêmico.

[OC-01..OC-10](../evals/output-contract-procedures.json) cobrem corpus semântico anotado, retenção integral de exemplos e contratos de fase, exceção decisória, auditoria, disponibilidade/elegibilidade, gates, profundidade, portabilidade e adoção. As anotações são juízo do avaliador sobre trechos concretos; scripts de teste não interpretam exegese nem classificam prosa livre. Regressões não constituem benchmark conversacional de modelo ou aprovação acadêmica integral.

`publish.py`, `deliver.py`, engine, policy, schemas, hooks, autorização e contratos de Gating/Fases I–VI não foram alterados. Histórico e perfis anteriores permanecem preservados; runs existentes não são migrados nem autorizados por esta revisão. Identidade e resultados novos ficam em `.output-contract-change/`, separados dos relatórios 0.3.0/0.3.1/0.3.2.


## Operational remediation 0.3 (2026-10-02)

This section records a new configuration, not a change to the historical audit.
The nineteen human-adopted criteria and pre-remediation findings are preserved in
`.remediation/audit-baseline.json`; CP-001 and the Phase I late guard remain
historical findings, now covered by separate regression procedures. The original
legacy inputs and architecture/spec-v0.1 remain unchanged.

| Operational criterion | Shared enforcement | Relevant executable procedure |
|---|---|---|
| 1 authorization origin | signed receipt + previous trust anchor + atomic consumption | authorization origin/replay/rotation scenarios |
| 2 search adoption | before/after mode and cycle gates for decisions and claims | create/update/batch search scenarios |
| 3 dependent review | forward/reverse/mediator/control dependency graph | supersession/control/publication cascade scenarios |
| 4 issues | individual disposition + preserved blocking links | issue/transport/limit scenarios |
| 5 candidates | materiality, outcome, grounded effect reference | pending and exception-label scenarios |
| 6 recovered universe | immutable captured batch inventory + unit/candidate reconciliation | missing/orphan/consolidated unit scenarios |
| 7 coverage | stable question identity + per-position/family/action grounds | coverage identity/limited-close scenarios |
| 8 provenance | captured evidence/access/object/use/mediation/limits | access, wrong-object, capture and mediator scenarios |
| 9 bridges | historical version/digest/IDs/auth bindings | checkpoint/resume/CP-001 scenarios |
| 10 version/history | one revision per logical batch, immutable versions and journal | batch/history/orphan scenarios |
| 11 failure | prepared journal + pending block + explicit recover | boundary and I/O/recovery fault injections |
| 12 writer authority | OS lock + expected revision + traced writer | stale and real process exclusion scenarios |
| 13 structural capability | mandatory closed-vocabulary validator | required/type/enum/extra/missing/unsupported scenarios |
| 14 closure/review | complete guard + signed scope + preserved closure | completed-run and legitimate partial review scenarios |
| 15 publication | bytes/hash/origin/control binding + transitive limits + deliver gate | missing/drift/pending/transitive-limit scenarios |
| 16 demonstration | reproducible result collector + runtime/manual split | run_checks report and eval procedure mapping |
| 17 auxiliary incorporation | producer/handoff/disposition/result/foundation links | primary and auxiliary incorporation scenarios |
| 18 phase competence | declared purpose/procedure/scope + preventive helper guard | reserved adjudications and preliminary controls |
| 19 contracts | recoverable profile per revision + explicit compatibility | contract drift/adoption/trust rotation scenarios |

Academic materiality, fidelity, exegesis and sufficiency remain principal-agent
judgments. Runtime test passes are scoped to operational contracts, not academic
correctness. The exporter for actual human authentication remains external and
unprovisioned in production; its absence blocks dependent gates explicitly.


## Hardening 0.3.1 (2026-10-05)

The nineteen criteria remain preserved in the original audit tree. AP-01 reinforces criteria 2/5/18; AP-02 criterion 3; AP-03 criteria 8/15; AP-04 criteria 11/12/15; AP-05 criteria 1/10/11/13/19; AP-06 criteria 9/10/11/12/13; AP-07 criteria 14/15; AP-08 criteria 1/14/15; AP-09 criteria 12/14/18 and historical isolation. Criteria 4/6/7/16/17 retain their existing enforcement and regressions; criterion 16 additionally separates the preserved pre-fix result from the final harness and report. See docs/07_HARDENING_v0.3.1.md and evals/hardening-procedures.json for causes, procedures, interactions and limits. Earlier observations in this document remain historical, not retroactive certification.

## Product revision 0.3.2 — explicit local authorization (2026-10-05)

Supersedes only the external origin authentication requirement of criterion 1.
The 0.3.1 implementation and clean-room results remain valid for their former
requirement; .hardening/.remediation and docs/06..07 are preserved historical
records. The prior package is preserved in .authorization-change/baseline/package.

| Contract | Preserved behavior / directly necessary adaptation | Regression |
|---|---|---|
| AUT-001..004, AUT-005 | Existing conversation recognition; grant only; deny/ambiguous/revoked/absence block; no phrase parser | local decision/CLI/gate tests |
| Criterion 1 | Local user message replaces signature; identical operation dimensions; stable message reference prevents rewrapping replay | local bindings, message and replay tests |
| Criteria 9/14 | Canonical consumption, waiting bridges, complete/review scopes unchanged | checkpoint/resume/recovery and existing review tests |
| Criterion 19 | Captured proposed local schema permits authorized adoption of prior requirement; versioned projection preserves prior consumed records | old-profile adoption/projection test |
| Criterion 16 | Explicit replacements of five authentication-specific procedure identities; original 95 retained or adapted | run_checks previous_suite replacement map |
| Other criteria / AP-01..09 | Same enforcement; no interpretive automation added | complete existing suite and AP regressions |
| LA-01..08 | Explicit procedure/property mapping for the local requirement; consistent catalog and executed references | evals/local-authorization-procedures.json and local_authorization_regressions in the current report |

Current normative contract is docs/08_LOCAL_AUTHORIZATION_v0.3.2.md. No current
normal gate needs an external exporter. Historical statements above describe
their dated configurations, not the current product requirement.

## Hardening operacional de performance 0.3.4 (2026-10-06)

A identidade 0.3.4-experimental remove somente recomputação de espelhos nas comparações de `validate_prepared`/`publish` e escrita física de destinos com bytes finais já presentes. `load_current`, cadeia histórica, validação global de espelhos, schemas/relações, preflight, bridges, publicações, fechamento, locks, stale-write e autorização conservam os critérios anteriores. No recovery, o preflight global continua admitindo somente bytes before/after; o writer preserva destinos já iguais a after. Bundles e imagens completas do journal são mantidos. Falhas de atomic write conservam a exceção original e recebem contexto estruturado; não há retry.

[PF-01..PF-06](../evals/performance-procedures.json) vinculam equivalência, contagem de cálculos/escritas, drift fora do write-set, recovery misto, corrupção histórica, logging, stale-write/exclusão e preservação acadêmica aos critérios 1/3/5/6/8/9/10/11/12/13/14/15/16/18/19. As dezenove propriedades conservam os limites de aprovação anteriores; critérios 10/11/13 recebem execução equivalente mais eficiente, 16 recebe comparação operacional medida, e 19 recebe nova identidade sem adoção de runs. Resultados e identidades novos ficam em `.performance-change/`; a cópia selada da 0.3.3 e todos os relatórios históricos permanecem separados. Constituição, contratos de fase e output contract não são alterados.
# Correção local F-01 — 2026-10-19

`alternative_decision_ids` integra `policy.references`: todo destino declarado deve
resolver uma decisão no estado proposto completo, inclusive quando criado depois
da referência no mesmo lote. O grafo operacional de revisão inclui esses vínculos,
para que mudanças em alternativas tornem os resultados e publicações dependentes
pendentes de reavaliação vinculada. Esse grafo não adjudica alternativas e não as
transforma em fundamentos positivos: a provenance e a transmissão de restrições
continuam usando os campos de fundamento próprios de cada registro.

Regressões específicas: `engineering/f01/test_f01.py`. Evidência, qualificação local
e limitações: `engineering/f01/REPORT.md`. A suíte histórica de engenharia não veio
no pacote operacional; sua aprovação não é presumida. Nenhum run existente foi
migrado e nenhum contrato foi adotado automaticamente. O-01 permanece sem causa
demonstrada; os espelhos da ocorrência preservada não foram reparados.



## OPS-01 — lifecycle, lock e R sem autoridade

Versão 0.3.9-HARD-CLI-OPS01-rc1. Responsabilidade de validação/checkpoint transferida dos hooks para operações explícitas coordenadas. Sem mudança metodológica; F-01 preservada. Reancoragem permanece obrigatória. Lock conserva erros nativos; refresh inviável sem autoridade é evitado, com invalidação intacta. Rastreio: docs/09_OPERATIONAL_OPS01.md; engineering/ops/tests.py, benchmark.py, REPORT.md e DEPLOYMENT.md. Gates centrais, stale-write, provenance e trilha continuam exercitados. Não houve adoção do run do estudo.

## Continuação delimitada — auditoria de 20/10/2026

Rastreio: docs/10_AUDIT_FOLLOWUP_20261020.md. ACH-02 transmite consequências de
antecedentes declarados (EPI-007); ACH-05 completa revisão transitiva por
candidatos/propostas (PST-003), sem os transformar em suporte positivo; ACH-01
permite maintain de dependentes posteriores existentes e escopados, preservando
competência e pendências exatas; ACH-06 aplica RSR-001 às adjudicações por issue e
impede material/not-required incoerente. ACH-12 verifica ST-010 já implementada
pela OPS2. Gates, pesquisa obrigatória e schemas históricos permanecem. Ensaios:
engineering/audit-followup/targeted_tests.py e resultados before/after, além das
regressões F-01 e OPS2 reexecutadas com saídas novas separadas. O registro OPS2
abaixo continua descrevendo os bytes e resultados da versão anterior.

## OPS-01 rc2 — retirada definitiva de R

Versão 0.3.9-HARD-CLI-OPS01-rc2. Integração temporária de R removida da produção: validação histórica integral direta, sem dispatch, monkeypatch, manutenção pós-commit, provisionamento, consulta a UPDATE ou campo operacional r. Backup canônico v3 não restaura sidecars aposentados. Preservados política F-01, schemas, contratos metodológicos, gates, autorizações, publicação, recovery e hooks limitados. Rastreio e avaliações: engineering/ops2/tests.py, run_regressions.py, qualify_final.py, benchmark.py, REPORT.md e DEPLOYMENT.md. Arquivos e identidades anteriores preservados em engineering/ops2/prior e nos registros históricos. Injeção de crash e medição pertencem somente aos testes de engenharia. Após a asserção de catálogo por cache, os wrappers passaram a suprimir bytecode antes dos imports; o lançamento sem -B é testado sob guarda de escrita, sem relaxar a exclusão de caches do pacote. Sem ADOPT_CONTRACT nesta continuação e sem execução do runtime no estudo.

## HOOKJSON01 — correção do transporte dos hooks

Versão 0.3.12-HARD-CLI-HOOKJSON01-rc1. Mudança funcional exclusiva de runtime/scripts/hook_bridge.py, com os mesmos bytes testados no laboratório Codex 0.163.0. Observações e diagnósticos ficam em strings permitidas pelo schema; sem mudança metodológica, canônica, de autorização ou desempenho. Rastreio: docs/09_OPERATIONAL_OPS01.md e casos HOOKJSON01 em docs/04_EVAL_SPEC_v0.1.md. RELEASE_TEST_INPUTS.json vincula evidência reutilizada e harness dirigido; relatórios finais e patch ficam em deliveries/hooks-json-20261022. Nenhum estudo é incluído ou adotado.
