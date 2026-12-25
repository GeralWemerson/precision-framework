> Historical description of the 0.1/0.2 prototype. Current operational architecture and calibrated scope: [remediation 0.3](06_REMEDIATION_ARCHITECTURE_v0.3.md). Original text retained below.

# Runtime Components — Precision Codex-Native v0.1

## 1. Componentes canônicos

### Orchestrator / Primary Exegetical Agent

Único componente com autoridade para integrar evidência em decisão exegética final.

### Skill Router

Carrega método e recursos sob demanda. Não é banco de estado.

### State Controller

Valida eventos e transições. Não interpreta texto bíblico.

### Registries

- Sources
- Evidence
- Candidates
- Issues
- Decisions
- Claims
- Authorizations
- Checkpoints

### Validators

Executam invariantes estruturais e de cobertura.

### Renderers

Transformam estado/decisões em saída humana sem expor os registries internos.

### Subagents

Especialistas read-heavy e bounded.

### Hooks

Persistência, snapshot e validação de contratos.

### Eval Harness

Executa regressões, trace grading e comparação de baselines.

---

## 2. Contratos entre componentes

### Subagent → Orchestrator

Subagente deve retornar:

- pergunta recebida;
- fontes/evidências encontradas;
- limitações;
- alternativas relevantes;
- nenhum write direto no estado canônico.

### Orchestrator → Registry

Somente informação que o agente decidiu incorporar é persistida no registry canônico.

### Registry → Validator

Validator pode detectar lacuna/contradição estrutural e devolver erro ou warning.

### Validator → Orchestrator

Validator não fornece conclusão exegética; fornece diagnóstico operacional.

### Hook → Runtime

Hook pode bloquear/alertar por falha estrutural prevista, mas não emitir autorização humana.

---

## 3. Políticas de escrita

- Um único writer canônico por run: o orchestrator/runtime controller.
- Subagentes são read-only por padrão.
- Toda mutação incrementa `revision`.
- Snapshot antes de compactação ou transição de fase.
- Registros históricos não são sobrescritos; são superseded.

---

## 4. Estrutura de run

```text
runs/<run-id>/
├── manifest.json
├── state.json
├── registries/
│   ├── sources.jsonl
│   ├── evidence.jsonl
│   ├── candidates.jsonl
│   ├── issues.jsonl
│   ├── decisions.jsonl
│   ├── claims.jsonl
│   └── authorizations.jsonl
├── checkpoints/
├── snapshots/
└── phases/
```

JSONL é candidato porque favorece append-only/auditoria; o protótipo deve comparar JSONL com arquivos JSON consolidados antes da decisão final.

---

## 5. Validators mínimos do protótipo

1. `validate_state_transition`
2. `validate_authorization`
3. `validate_registry_schema`
4. `reconcile_dense_source_to_candidates`
5. `validate_material_candidates_closed`
6. `validate_open_issue_carryforward`
7. `validate_claim_evidence_links`
8. `validate_metadata_confirmation`
9. `validate_phase_boundary`
10. `validate_checkpoint_consistency`

---

## 6. Hooks candidatos

- `SessionStart`: localizar run e oferecer ponte mínima de estado.
- `PreCompact`: observação limitada de metadados, sem lock, validação integral ou snapshot. Ambos os hooks exigem resume explícito antes do trabalho dependente e reancoragem no substrato preservado após compactação. Checkpoints/snapshots são operações explícitas coordenadas.
- `PostCompact`: reancorar por ponte curta.
- `SubagentStop`: validar pacote retornado.
- `Stop`: apenas warning se estado ficou inconsistente; não continuar trabalho automaticamente.

---

## 7. Custom agents candidatos

### source_researcher

- read-only;
- busca especializada delimitada;
- não adjudica tese.

### evidence_verifier

- read-only;
- confere localização, metadado e fidelidade fonte→objeto.

### adversarial_auditor

- read-only;
- procura falhas materialmente relevantes em snapshot da síntese.

Número inicial máximo: 3 tipos customizados. Mais agentes exigem evidência de ganho em eval.
