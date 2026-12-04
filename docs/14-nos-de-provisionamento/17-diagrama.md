# Diagrama

```mermaid
flowchart TD
  P[PedidoAdmissaoValidado + PlanoAcessos] --> B[Barreira determinística]
  B -->|elegíveis| D[Distribuição por SistemaExterno]
  D --> E[FunctionNode e-mail]
  D --> G[FunctionNode GitHub]
  D --> C[FunctionNode chat]
  D --> N[FunctionNode nuvem]
  E --> X[Executor resiliente]
  G --> X
  C --> X
  N --> X
  B -.sensíveis sem autorização.-> A[Adiadas]
  X --> R[ResultadoProvisioningSystem]
  R --> J[Junção futura]
```
