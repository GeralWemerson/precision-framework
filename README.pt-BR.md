# PRECISION — Pesquisa com IA e governança epistemológica

Framework experimental de pesquisa assistida por IA, originalmente desenvolvido para exegese bíblica acadêmica rigorosa e integrado ao Codex CLI. Preserva distinções entre evidência, hipótese, inferência e decisão, com estado persistente, validação determinística, autorização humana explícita e subagentes delimitados.

A metodologia é regida pela [constituição original](factory/docs/01_CONSTITUICAO_METODOLOGICA_v0.1.md). O runtime não substitui o julgamento interpretativo do pesquisador ou do agente principal. O potencial de aplicação em outros domínios ainda precisa ser demonstrado.

## Versão e uso

Snapshot original: `0.3.12-HARD-CLI-HOOKJSON01-rc1`. A pasta `factory/` é preservada byte a byte, separada da camada pública de documentação e testes. O ambiente operacional declarado é Windows x64, CPython 3.14.0 e Codex CLI. A integração com Claude Code está no roadmap e não está implementada.

- [Instalação original](factory/INSTALLATION.md) e [início rápido](docs/QUICKSTART.md).
- [Arquitetura](docs/ARCHITECTURE.md) e [limites de verificação](docs/VERIFICATION.md).
- [Contribuições](CONTRIBUTING.md), [segurança](SECURITY.md) e [roadmap](ROADMAP.md).

Execute `python -B -m unittest discover -s tests -v` na raiz pública para os testes estáticos independentes. A validação estática não é certificação de segurança, de prontidão acadêmica ou de compatibilidade operacional. Não há estudo ativo, credencial ou autorização a reutilizar na distribuição.

Licença MIT. Fontes acadêmicas externas permanecem sujeitas aos direitos e termos próprios.
