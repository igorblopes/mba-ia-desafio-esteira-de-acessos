# 5. Grafo principal

```text
N0 receber/recuperar pedido
  -> N1 interpretar texto (agente)
  -> N2 validar schema
  -> N3 consultar MCP
  -> N4 validar canônicos
  -> [pendência dado faltante/inválido -> persistir -> aguardando_resposta]
  -> N5 roteia admissão/desligamento
  -> N6 workflow especializado
  -> N7 consolidar e verificar invariantes
  -> N8 persistir concluído/falhou
  -> N9 responder API
```

Cada nó determinístico registra auditoria. Nenhum nó de escrita é alcançável enquanto N2–N4 não produzirem dados válidos. Recuperação reentra pelo estado persistido, não pelo texto reprocessado sem controle.

| Nó | Tipo | Entrada/saída | Transições |
|---|---|---|---|
| N0 | determinístico | pedido id → agregado | novo/recuperado |
| N1 | probabilístico | texto → estrutura parcial | schema inválido/final |
| N2 | determinístico | estrutura → validada | pergunta/falha |
| N3 | integração MCP | ids humanos → canônicos | entidade encontrada/não encontrada |
| N4 | determinístico | entidades → perfil válido | pendência/falha |
| N5 | determinístico | tipo → rota | admissão/desligamento |
| N6 | workflow | perfil → resultados | aguardar, retry, erro |
| N7 | determinístico | resultados → consistência | continuar/falhar |
| N8 | persistência | estado → snapshot | concluído/falhou |
| N9 | API | snapshot → JSON | fim |

