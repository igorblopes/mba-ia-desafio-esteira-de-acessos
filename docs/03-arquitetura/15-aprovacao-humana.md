# 15. Aprovação humana

Depois do fan-out não sensível, persistir pendência `aprovacao` com gestor e recursos sensíveis; estado público vira `aguardando_resposta`. A resposta é `{"aprovado": true|false}` na rota oficial.

O consumo é transacional por `pendencia_id` e `pedido_id`. Aprovado executa exatamente as operações sensíveis; recusado registra decisão e encerra ramo sem erro. Repetição recebe 409. A pendência e decisão sobrevivem ao reinício porque são dados de negócio, independentemente da memória do Runner.

`RequestInput` pode representar a pausa ADK, mas não será a única fonte de persistência. A integração real e a possibilidade de irmãos continuarem serão validadas no Passo 5; fallback é retornar a pendência pela API após os não sensíveis e reconstruir a execução na resposta.

