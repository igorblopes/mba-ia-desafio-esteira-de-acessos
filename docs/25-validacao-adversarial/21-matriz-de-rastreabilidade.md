# Rastreabilidade

| Requisito | Garantia | Componente | Evidência | Status |
|---|---|---|---|---|
| Retry limitado | G3 | `RetryPolicy` | chat 3×503 + sucesso | validado |
| Chave estável do chat | G3 | `ChatResilientStrategy` | operação e código | validado isoladamente |
| Reconciliação de nuvem | G3 | `CloudResilientStrategy` | 504 + consulta + 1 POST | validado |
| Paralelismo externo | G4 | adaptadores reais | quatro intervalos sobrepostos | complementar |
| Carla oficial | G4 | API/grafo | sem evidência | bloqueado |
| Renata oficial | G3/G4 | API/grafo | sem evidência | bloqueado |
