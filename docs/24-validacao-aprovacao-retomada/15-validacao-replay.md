# Replay

`HttpWorkflowService` rejeita uma resposta quando não existe pendência ativa correspondente, e a rota converte `PendenciaConflito` em HTTP 409. O comportamento está coberto pelo contrato implementado, mas não há evidência de execução do replay no cenário oficial porque a abertura da API não está integrada ao executor de admissão.
