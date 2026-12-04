# Barreira de provisionamento

Os nós existentes continuam sendo a única via de escrita. Quando configurado
com `decision_repository`, `DeterministicProvisioningService` compara a decisão
recebida com o registro persistido antes de executar recursos sensíveis. Sem
decisão, eles permanecem adiados; com recusa, permanecem recusados.
