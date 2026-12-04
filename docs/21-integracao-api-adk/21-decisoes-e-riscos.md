# Decisões e riscos

O Runner é reconstruído por execução, mantendo a App estável e a sessão
persistente. A projeção do output ADK para o `Pedido` é um callback explícito,
pois o domínio é a fonte de verdade do resultado de negócio. A composição
definitiva desse callback com provisionamento e desligamento ainda precisa ser
validada nos cenários oficiais. A etapa é, portanto, parcialmente concluída.
