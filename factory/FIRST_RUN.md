# Primeiro uso

Comece no diretório da instalação, com o intérprete suportado. Antes da criação de um run, status/resume sem `--run` informam que não há run selecionado. Esse é o estado de fábrica esperado.

Uma criação explicitamente autorizada usa somente o comando existente:

`python -B runtime/scripts/init_run.py "ESCOPO-REAL-AUTORIZADO" --run-id IDENTIFICADOR-NOVO --activate`

Isso cria revisão 0 e captura os contratos do pacote instalado. Não copia história nem adota o contrato de um run antigo. O conteúdo e as fases posteriores continuam sujeitos aos gates humanos.

Execute `status.py --run runs/IDENTIFICADOR-NOVO` para observação e `resume.py --run runs/IDENTIFICADOR-NOVO` para validação integral. Somente a segunda operação pode declarar `CANONICAL-READY`; a autorização não é inferida desse estado. Respeite phase/mode, elegibilidade e grants aplicáveis.

## Operação atual

R foi aposentado. Não há provisionamento, reconstrução, manutenção de prova ou credencial a obter. Registros e hashes anteriores continuam preservados como histórico.


OPS-01: hooks/status são observação limitada. Coordene uma operação explícita por run e aguarde resume completo antes do trabalho dependente. Após resposta interrompida, examine HEAD/história/journal e nunca reaplique automaticamente autorização ou mutação. Consulte RUNBOOK_EXPLICIT.md.
