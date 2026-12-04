# Rastreabilidade e riscos

| Requisito | Componente | Evidência | Status |
|---|---|---|---|
| Retry limitado e backoff | `executor.py` | política de 4 tentativas | implementado |
| Chat sem duplicidade | `ChatResilientStrategy` | 3×503 + 201, 1 registro | comprovado |
| Nuvem sem retry após 504 | `CloudResilientStrategy` | 1 POST + consulta | comprovado |
| Persistência dos nós finais | integração futura | repositórios existentes | pendente |
