# Consistência aplicação e ADK

O banco de negócio e o SqliteSessionService podem compartilhar arquivo, mas não compartilham uma transação Python única. A associação pedido–sessão é persistida separadamente e validada por unicidade.

Janela conhecida: uma transação da aplicação pode confirmar uma resposta antes de a retomada ADK ser iniciada. A resposta permanece registrada e pode ser descoberta; a retomada idempotente será responsabilidade do serviço de aplicação futuro.

Não há promessa de atomicidade distribuída nem duplicação de eventos nativos ADK no histórico de negócio.
