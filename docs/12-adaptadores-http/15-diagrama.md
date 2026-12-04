# Diagrama de integração

```mermaid
flowchart LR
  APP[Aplicação determinística] --> PORTS[Ports de integração]
  PORTS --> HTTP[HttpClient assíncrono]
  HTTP --> E[Adaptador e-mail]
  HTTP --> G[Adaptador GitHub]
  HTTP --> C[Adaptador chat]
  HTTP --> N[Adaptador nuvem]
  E --> S1[Simulador e-mail]
  G --> S2[Simulador GitHub]
  C --> S3[Simulador chat]
  N --> S4[Simulador nuvem]
  N -.504.-> A[Resultado ambíguo]
  A --> R[Reconciliação futura]
```
