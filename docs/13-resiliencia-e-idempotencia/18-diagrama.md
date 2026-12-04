# Diagramas

```mermaid
sequenceDiagram
  participant E as Executor
  participant S as Estratégia
  participant X as Sistema externo
  participant Q as Consulta
  E->>S: tentativa com chave estável
  S->>X: HTTP
  X-->>S: 503 ou 504
  alt falha sem efeito
    E->>E: backoff assíncrono
    E->>S: mesma operação, nova tentativa
  else resultado ambíguo
    S->>Q: reconciliar estado
    Q-->>S: estado + identificador físico
    S-->>E: estado confirmado sem novo POST
  end
```
