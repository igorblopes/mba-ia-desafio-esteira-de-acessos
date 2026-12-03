# 9. Matriz de rastreabilidade

| Requisito | RN/G | Cenário | Critério de aceite | Evidência |
|---|---|---|---|---|
| RF-001/017 | RN-001, contrato | C-02–C-11 | Rotas, campos, 200/201/404/409 corretos | Respostas HTTP |
| RF-002–005 | RN-001–003 | C-03/C-04/C-11 | Estrutura, pergunta e validação MCP | GET, trilha, log |
| RF-006 | RN-005/G1 | C-02/C-04/C-07/C-08/C-12 | Verificador 0 e política em código | Estado, código-fonte |
| RF-007–011 | RN-006–012/G2 | C-05–C-07 | Gestor, não sensíveis, aprovação, recusa, 409, restart | GET, estado, trilha |
| RF-012–013 | RN-013–014/G3 | C-08 | Sem duplicidade com 503/504 | Registro e estado |
| RF-012 | RN-015/G4 | C-02 | Intervalos sobrepostos | `admin/registro` |
| RF-014–016 | RN-003, RN-016–017/G5 | C-09/C-10 | Revogação integral, retry e terceiro intacto | Verificador/estado |
| RF-018–020 | RN-018 | C-07/C-11 | Auditoria persistente e completa | Trilha |
| RF-019 | RN-012 | C-07/C-11 | Pendência/trilha após reinício | GET/trilha |
| RNF-001–004 | G3/G5 | C-08–C-10 | Resiliência, reconciliação e idempotência | Registro/estado |
| RNF-005 | G4 | C-02 | Paralelismo observável | Inícios/fins |
| RNF-006/008/015 | G2 | C-07/C-11 | Persistência, auditoria e consumo único | GET, trilha, 409 |
| RNF-009–012 | RT-001–005, RT-011 | C-01/C-12 | Ambiente reproduzível e sem segredo | `uv`, Git |
| RNF-011/013/014 | G1/G5 | C-09/C-12 | Integridade, política isolada, terceiros preservados | Diff/inspeção/estado |
| RT-006/009/010 | RF-003/G1 | C-11/C-12 | MCP usado, sem leitura/import proibido | Log e inspeção |
| RT-007/014/015 | contrato | C-01/C-12 | Porta, contrato e README final | Execução/revisão |
| RT-008/016 | escopo | C-12 | Pastas preservadas e sem implementação nesta etapa | Diff desta etapa |

## Cobertura de critérios

Os critérios de execução/entrega, agente/diretório, G1–G5, auditoria e contrato/README estão cobertos pelos agrupamentos acima. Cada cenário C-01 a C-12 possui linha correspondente no documento de cenários e ao menos uma referência na matriz; critérios de segurança, persistência, paralelismo e integridade também possuem evidência observável, não apenas descrição.

