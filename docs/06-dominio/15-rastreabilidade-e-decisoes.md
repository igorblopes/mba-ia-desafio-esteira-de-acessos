# Rastreabilidade e decisões

| Requisito ou garantia | Modelo ou contrato | Validação | Status |
|---|---|---|---|
| G1 política determinística | interpretação separada de plano | PlanoAcessos | contribuição implementada |
| G2 aprovação humana | pendência, decisão e recursos sensíveis | cenários 04–06 | contribuição implementada |
| G3 idempotência | identidade, operação, tentativa e chave | cenários 09–11 | contrato definido |
| G4 paralelismo | operações e resultados independentes | EstadoWorkflow | contrato definido |
| G5 desligamento | colaborador confirmado e revogações | cenário 12 | contribuição implementada |
| API oficial | schemas públicos | cenário 15 | contrato implementado |

Decisão preservada: domínio independente de ADK e infraestrutura. Persistência, política, adaptadores e efeitos continuam nos próximos passos. A configuração src versus pacote raiz permanece uma pendência de empacotamento, sem alterar o simulador nimbus.
