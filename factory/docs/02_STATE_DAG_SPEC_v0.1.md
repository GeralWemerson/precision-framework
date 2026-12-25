# State + DAG Specification — Precision Codex-Native v0.1

## 1. Decisão arquitetural

O pacote 1.0.1 modela 30 estados enumerados. Para o novo sistema, a primeira hipótese é substituir a explosão combinatória por **estado composicional**:

- `phase` — onde a exegese está epistemologicamente;
- `mode` — o que o runtime está autorizado a fazer naquele momento;
- `status` — condição operacional;
- `authorization_kind` — qual decisão humana é necessária;
- registries separados — evidências, candidatos, questões, decisões e claims.

Isso mantém as regras claras sem criar um estado novo para cada combinação `fase × busca × espera × síntese`.

---

## 2. Fases

Ordem principal:

1. `gating`
2. `phase-1`
3. `phase-2`
4. `phase-3`
5. `phase-4`
6. `phase-5`
7. `phase-6` opcional/condicional
8. `complete`

A ordem é epistemológica, não apenas editorial.

---

## 3. Modos

### `phase-entry`

Estado inicial de uma fase já autorizada. O agente:

- carrega somente o módulo da fase;
- lê estado/questões dependentes;
- determina se **nova pesquisa externa** é materialmente necessária;
- registra `research_required`.

Transições:

- `research_required=true` → `search`;
- `research_required=false` → `synthesis`.

**Exceção:** Gating e Fase I começam com pesquisa dirigida obrigatória conforme os contratos legados, salvo impossibilidade de ferramenta/acesso explicitamente registrada.

### `search`

Permitido:

- localizar/ler/triagem de fontes;
- registrar evidência;
- atualizar candidate set quando aplicável;
- abrir questões materiais;
- qualificar limites.

Proibido:

- produzir a síntese da fase;
- fechar decisão reservada à síntese;
- avançar de fase.

Evento de saída:

`SEARCH_COMPLETE` → `awaiting-synthesis-authorization`.

### `awaiting-synthesis-authorization`

Nenhuma síntese material é executada.

Eventos válidos:

- `AUTHORIZE_SYNTHESIS` → `synthesis`;
- `ADD_SEARCH_SCOPE` → `search`;
- `PAUSE` → `status=paused`.

### `synthesis`

Permitido:

- interpretar evidências já recuperadas;
- adjudicar questões dentro da fronteira da fase;
- gerar decisões/claims;
- renderizar a síntese integral ao usuário na superfície analítica apropriada, conforme [output-contract.md](../.agents/skills/precision-exegesis/references/output-contract.md); uma publicação completa, corrente e elegível satisfaz essa exposição, seguida de handoff conversacional, sem segunda renderização integral no chat;
- criar checkpoint.

Proibido:

- nova busca externa silenciosa;
- avançar fase sem gate quando exigido.

Se surgir nova lacuna externa material:

1. criar `issue`;
2. salvar `return_context`;
3. transicionar para `search`;
4. após busca, exigir nova autorização;
5. retornar ao ponto dependente da síntese.

### `awaiting-phase-authorization`

Usado após checkpoint quando a próxima fase exige autorização.

Eventos válidos:

- `AUTHORIZE_NEXT_PHASE` → incrementa `phase`, `mode=phase-entry`;
- `PAUSE`;
- pedido de esclarecimento/revisão da fase concluída sem mudar fase canônica.

### `audit`

Modo especial de `phase-6`. Pode existir sem nova busca. Se auditoria exigir nova evidência externa, abre subciclo `search` com `return_context` apontando para auditoria.

### `complete`

Estado terminal da execução, mas artefatos permanecem reabertos para nova revisão se o usuário iniciar explicitamente uma revisão posterior. Essa revisão deve criar nova `revision` e nunca sobrescrever silenciosamente o histórico.

---

## 4. Estado operacional

Exemplo:

```json
{
  "schema_version": "0.1",
  "run_id": "heb-1-1-4-001",
  "passage": "Hebreus 1:1-4",
  "phase": "phase-2",
  "mode": "awaiting-synthesis-authorization",
  "status": "active",
  "revision": 14,
  "awaiting_authorization": true,
  "authorization_kind": "synthesis",
  "research_required": true,
  "return_context": null,
  "working_text_id": "text-003",
  "open_issue_ids": ["issue-007"],
  "material_candidate_ids": ["cand-002"],
  "active_research_question_ids": [],
  "last_checkpoint_id": "cp-phase-1",
  "last_snapshot_id": "snap-014"
}
```

---

## 5. Eventos do runtime

Eventos permitidos:

- `INIT_RUN`
- `ENTER_PHASE`
- `SET_RESEARCH_REQUIRED`
- `START_SEARCH`
- `REGISTER_SOURCE`
- `REGISTER_EVIDENCE`
- `REGISTER_CANDIDATE`
- `OPEN_ISSUE`
- `SEARCH_COMPLETE`
- `AUTHORIZE_SYNTHESIS`
- `START_SYNTHESIS`
- `REQUIRE_COMPLEMENTARY_SEARCH`
- `ADOPT_DECISION`
- `REGISTER_CLAIM`
- `RESOLVE_ISSUE`
- `PHASE_COMPLETE`
- `AUTHORIZE_NEXT_PHASE`
- `OPEN_AUDIT`
- `AUDIT_COMPLETE`
- `PAUSE`
- `RESUME`
- `COMPLETE_RUN`
- `REOPEN_DEPENDENCY`

O validator deve rejeitar transição impossível, mas nunca inventar a transição correta no lugar do agente/humano.

---

## 6. Regras de transição fundamentais

### ST-001

`search → synthesis` diretamente é proibido. Deve existir autorização humana registrada entre os modos quando uma nova busca externa ocorreu.

### ST-002

`awaiting-synthesis-authorization → synthesis` exige evento `AUTHORIZE_SYNTHESIS` válido para a fase atual.

### ST-003

`awaiting-phase-authorization → next phase` exige evento `AUTHORIZE_NEXT_PHASE` válido.

### ST-004

Subagente não pode emitir evento de autorização.

### ST-005

Hook não pode emitir evento de autorização.

### ST-006

`PHASE_COMPLETE` exige que questões bloqueadoras não estejam silenciosamente abertas. Elas podem continuar abertas apenas quando o checkpoint as carrega explicitamente para a próxima fase.

### ST-007

Fase I não pode concluir se existir candidato `material` com `adjudication_status=not-started`.

### ST-008

Fase V não pode concluir se existir claim central dependente de questão aberta que a síntese omite.

### ST-009

Quando uma decisão upstream é `superseded`, o runtime deve localizar `downstream_claim_ids`/dependências e marcar para revisão; não reexecutar todo o protocolo por padrão.

### ST-010

Compactação nunca altera `phase`, `mode`, decisões ou registries; apenas muda contexto conversacional. O estado durável é a autoridade operacional.

---

## 7. DAG de dependências

### 7.1 Dependências duras

```text
working text
   ↓
textual decision / residual readings
   ↓
lexical + morphological + syntactic analysis
   ↓
rhetorical analysis
   ↓
intertextual classification
   ↓
final synthesis
```

Uma camada downstream pode solicitar reabertura upstream, mas não reescrever o upstream silenciosamente.

### 7.2 História

História é parcialmente paralela, porém subordinada:

```text
textual evidence ───────────────┐
                               ├─► historical reconstruction
external historical evidence ──┘
```

Reconstrução não pode determinar previamente o léxico.

### 7.3 Auditoria

```text
claims + decisions + evidence + open issues
                    ↓
           adversarial audit
                    ↓
    correction / qualification / stable
```

---

## 8. Paralelização interna

O DAG permite paralelismo somente quando os nós não dependem semanticamente da saída uns dos outros.

### Permitido

- pesquisadores procurando linhas independentes de evidência;
- verificadores conferindo metadados independentes;
- candidatos intertextuais independentes;
- auditor adversarial após snapshot estável.

### Não permitido por padrão

- crítica textual e análise morfológica da forma ainda não estabelecida em paralelo sem registrar ramos explícitos;
- léxico e sintaxe como especialistas independentes que ignoram o mesmo co-texto;
- intertexto decidindo acepção lexical;
- auditor escrevendo correção diretamente no estado canônico.

---

## 9. Subciclo de busca complementar

Durante `synthesis`:

```text
SYNTHESIS
   │
   ├─ lacuna externa não material → qualificar e continuar
   │
   └─ lacuna externa material
         ↓
   REQUIRE_COMPLEMENTARY_SEARCH
         ↓
       SEARCH
         ↓
 SEARCH_COMPLETE
         ↓
 AWAITING_SYNTHESIS_AUTHORIZATION
         ↓ user authorization
      SYNTHESIS (return_context)
```

Esse mecanismo substitui a necessidade de reconstruir uma segunda state machine para cada fase.

---

## 10. Retomada pós-interrupção/compactação

Ordem de reconstrução mínima:

1. `run-state.json`;
2. último checkpoint;
3. open issues;
4. decisões materiais da fase atual e anteriores diretamente dependentes;
5. candidate set se Fase I ou dependência textual estiver ativa;
6. evidence/claims somente na porção necessária à operação atual;
7. módulo metodológico correspondente.

Não reler automaticamente todo o corpus metodológico nem toda a execução.

---

## 11. Invariantes que a state machine NÃO deve tentar resolver

- se uma variante é original;
- se um termo tem determinada acepção;
- se um aoristo contribui de uma forma discursiva específica;
- se há quiasmo;
- se uma alusão é intencional;
- se uma reconstrução histórica é a melhor.

Essas questões pertencem ao agente exegético, sob a Constituição metodológica.
