# Cinco garantias

1. G1: PolicyLoader e PolicyEngine calculam a política.
2. G2: ApprovalService, RequestInput e a barreira de provisionamento controlam sensíveis.
3. G3: ResilientOperationExecutor, chaves estáveis e reconciliação evitam repetição insegura.
4. G4: quatro ramos e JoinNode executam e consolidam sistemas independentes.
5. G5: OffboardingService descobre, revoga e confirma ausência.

G1 e G5 têm evidência mais integrada; G2–G4 permanecem parciais na API padrão. O README aponta código, evidências e limites.
