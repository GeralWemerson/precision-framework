# Recovery

Não provoque falhas para demonstrar prontidão em um run real. Preserve diagnóstico e use o entrypoint correspondente à condição observada.

- Inicialização pendente: `recover.py --run RUN --initialization`.
- Journal pendente: `recover.py --run RUN --tx TX-REAL`.
- Depois: novo `resume.py --run RUN` e conferência de revisão, pending, phase/mode e autorizações consumidas.

Recovery não concede nova fase nem sintetiza pesquisa. Não tomar lock por idade/PID, apagar `.writer.lock`, retroceder HEAD/journal ou reaplicar autorização de resultado incerto. Aguarde o writer coordenado terminar. Erros de acesso, aquisição e filesystem conservam os detalhes nativos.


R foi aposentado. Sidecars antigos permanecem históricos e não são consultados, reconstruídos ou restaurados como componentes operacionais. Journal canônico pendente continua bloqueando trabalho dependente. Hooks/status permitem observação limitada; resume explícito continua obrigatório. Consulte RUNBOOK_EXPLICIT.md e engineering/ops2/DEPLOYMENT.md.
