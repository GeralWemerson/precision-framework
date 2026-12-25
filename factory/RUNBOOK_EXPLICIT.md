# Operação explícita — OPS-01

Use a instalação como cwd, o Python suportado e um run explicitamente selecionado.

1. Verifique a distribuição e a candidata: `distribution/verify.py --installed --expect-id DIST1-...` e `runtime/scripts/verify_installation.py`.
2. Abra a sessão. SessionStart e PreCompact observam apenas metadados limitados, sem lock, snapshot, validação integral, mutação ou subprocesso. Observação **não equivale a validação**. Falhas de observação continuam visíveis e têm saída não zero; nenhuma observação libera trabalho dependente.
3. Use `status.py --run runs/ID` para diagnóstico de leitura, inclusive com writer busy. A leitura não transacional pode estar incompleta ou incoerente durante escrita; ausência de pending observado não demonstra integridade, ausência de writer ou elegibilidade.
4. Coordene uma operação explícita por run. Execute `resume.py --run runs/ID` e aguarde sua conclusão, mesmo que demore minutos. Não lance outro resume/mutação/checkpoint/recovery sobre o mesmo run enquanto houver operação em curso. O lock do kernel é a exclusão final; diagnóstico e hooks não concorrem por ele.
5. Somente após validação canônica bem-sucedida e verificações/gates exigidos, retome o trabalho dependente permitido por phase/mode. Após compactação, releia o contrato de fase, os registros pertinentes e o substrato completo de evidências preservadas. Resumo de contexto não redefine o universo evidenciário.
6. Mutações/publicação continuam usando comandos públicos e `--expected-revision`. Checkpoints e snapshots necessários usam `checkpoint.py`/`snapshot.py` explicitamente, sob a mesma coordenação e com revisão esperada; não há revisão por evento de ciclo de vida. Execute novo resume após mutação ou recuperação.

`WRITER_BUSY` identifica contenção da chamada de aquisição. Outros erros de acesso/filesystem/aquisição mantêm classe, mensagem, errno e winerror disponíveis. Não apagar `.writer.lock`, tomar lock por idade nem inferir proprietário por existência ou PID. A sessão e o diagnóstico podem abrir com writer busy; isso não libera trabalho acadêmico dependente, mutações ou publicação.

Se perder a resposta ou interromper uma operação, primeiro examine metadados, HEAD, história e journals por leitura. Não reaplique automaticamente autorização ou mutação: o commit pode ter ocorrido. Journal pendente exige recovery explícito suportado, após coordenação e conferência do tx; depois resume completo. Uma autorização já consumida continua consumida.

R foi aposentado. A validação canônica integral é o caminho direto de produção. `CANONICAL-READY` indica carga canônica validada; phase/mode, elegibilidade e autorizações continuam restringindo o trabalho. Não há campo operacional `r`, consulta a UPDATE, provisão ou manutenção de R. Capturas contratuais e sidecars anteriores permanecem históricos. Corrupção, drift e journal pendente continuam bloqueando os caminhos públicos.

Os limites cooperativos da observação são 64 KiB por arquivo de metadados, 128 entradas de journal e 0,25 s; timeout externo de cada hook: 5 s. Um I/O do sistema operacional pode exceder o orçamento cooperativo; o host encerra apenas aquele processo de hook, que não possui filhos. Hooks não prometem detecção integral de drift/corrupção.

Consulte RECOVERY.md, docs/09_OPERATIONAL_OPS01.md e engineering/ops2/DEPLOYMENT.md. Esta candidata não foi adotada pelo estudo ativo.
