# Autorização humana local — configuração 0.3.2

A autorização explícita do usuário na conversa é a autoridade suficiente para
human gates do Precision Codex. Este é o único fluxo normal de autorização.
A mudança é uma revisão de requisito de produto após uso real. A 0.3.1
implementou corretamente a exigência mais forte então adotada; seus relatórios,
auditorias, configurações e contratos capturados permanecem históricos.

## Regra existente preservada

O contrato conversacional vigente determina se a mensagem autoriza claramente
a operação pendente. Uma pergunta lateral ou comentário não autoriza síntese.
Negativa, ambiguidade, revogação e ausência não são grant. Não existe parser de
frases no runtime, nem foi criada lista nova de palavras aceitas. O principal
continua responsável por aplicar essa regra ao texto e ao contexto reais.

O runtime recebe a classificação já realizada: decision=grant, deny, ambiguous
ou revoked. Somente grant de human_role=user pode atravessar o gate esperado.
A manifestação contém id, source_ref estável da mensagem do usuário, message
literal, message_sha256, decision e operation. A operação deve coincidir
exatamente com run_id, event, phase, base_revision, cycle_id e scope atuais.
O digest preserva integridade de conteúdo; não prova identidade humana.

O principal deve parar no gate, aguardar a manifestação e registrar somente
uma mensagem realmente recebida do usuário. Não fabricar mensagem ou source_ref,
não converter negativa/ambiguidade em grant, não inferir nova autorização de
resume, checkpoint, compaction ou autorização passada. A identidade da mensagem
é estável: trocar o id do registro não permite consumir o mesmo source_ref outra
vez. Uma nova resposta do usuário possui sua própria referência.

## Fluxo suportado

1. O agente chega ao gate e interrompe a progressão.
2. O usuário manifesta sua decisão na própria conversa.
3. O principal reconhece a decisão pela regra existente e copia a mensagem real
   e sua referência estável para a manifestação vinculada à operação pendente.
4. transition.py recebe --authorization-json (JSON interno; - lê stdin) ou
   --authorization (arquivo da manifestação). Esta representação é registro
   interno, sem autenticação adicional exigida ao usuário.
5. engine.mutate valida base, gate, manifestação e demais invariantes. O evento
   de autorização e consumed_by são consolidados na mesma mutação da transição.
6. O agente continua somente após consolidação válida. Pending exige recovery.

Um --user-signal avulso omite identidade e bindings; por isso continua recusado.
Não há exporter, assinatura obrigatória, chave, trust store, SIGNED_EXTERNAL,
modo de alta garantia, fallback ou segundo fluxo de autenticação.

## Contratos e histórico

Perfis continuam capturados por revisão. ADOPT_CONTRACT exige autorização local
para seu from/to/compatibility/affected_refs/escopo exatos; não autoriza síntese
ou outra transição. Na adoção do requisito novo, sua manifestação é validada
com o schema local da proposta capturada, permitindo atualizar um contrato 0.3.1
sem exigir seu antigo exporter. Registros já consumidos no formato anterior são
projetados para os mesmos campos semânticos locais na nova revisão, mantendo
id, source_ref, mensagem/digest, decisão, operation e consumed_by. Os registros
anteriores completos e schemas antigos permanecem nos versions/journals/profiles
imutáveis. Essa projeção de dados históricos não aceita novas assinaturas e não
é um modo alternativo de autenticação.

Nenhum run existente é automaticamente adotado, reaberto ou autorizado por esta
instalação. O run histórico 0.1 permanece read-only. Gates, BUSCA/SÍNTESE,
competência de fase, dependências, provenance, candidates, issues, writer,
recovery, publicação e complete/review mantêm seus controles da 0.3.1.

## Alcance

A autoridade é a interação local do usuário com o principal. O runtime verifica
registro, classificação declarada, bindings, integridade e consumo; não possui
acesso independente ao transporte da conversa e não julga linguagem natural.
Os testes mecânicos demonstram esse contrato com manifestações simuladas e
mensagens concretas. Reconhecimento acadêmico/conversacional em uso real continua
responsabilidade do agente e de avaliação correspondente. Isso é o limite
intencional do novo requisito, não promessa de autenticação contra um principal
malicioso. Os demais limites locais de filesystem, durabilidade elétrica,
fidelidade de aquisição e avaliação acadêmica permanecem.

## Rastreabilidade

AUT-001..004 e RT-001..005 continuam; AUT-005 explicita a autoridade local.
O critério 1 muda exclusivamente sua prova de origem. Critérios 9/14/19 usam a
mesma manifestação em bridges/revisão/adoption, sem alterar suas garantias.
Critério 16 registra substituições explícitas dos testes de autenticação antiga.
Critérios 2..8, 10..13, 15, 17 e 18 conservam enforcement. Regressões pertinentes
estão em test_local_authorization.py e nos testes operacionais/adversariais/de
integração adaptados; AP-01..AP-09 permanecem.

LA-01..LA-08 em `evals/local-authorization-procedures.json` vinculam explicitamente
os casos locais às propriedades pertinentes. O coletor exige versão consistente
do catálogo, caminhos sem duplicatas e referências de procedimentos efetivamente
executados. O fechamento e a identidade da configuração testada ficam em
`.authorization-change/`, preservando os relatórios anteriores. O inventário
SHA-256 de distribuição inclui testes/evals e é distinto do profile operacional
capturado por revisão; nenhum deles autentica a origem humana.
