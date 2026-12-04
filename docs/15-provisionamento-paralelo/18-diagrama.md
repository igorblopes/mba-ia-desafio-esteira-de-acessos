# Diagrama do grafo

```mermaid
flowchart TD
  S((START)) --> P[preparar_provisionamento]
  P --> E[provisionar_email]
  P --> G[provisionar_github]
  P --> C[provisionar_chat]
  P --> N[provisionar_nuvem]
  E --> J[aguardar_ramos_provisionamento]
  G --> J
  C --> J
  N --> J
  J --> F[consolidar_provisionamento]
```
