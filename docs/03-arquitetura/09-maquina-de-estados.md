# 9. Máquina de estados

## Estados públicos

`aguardando_resposta`, `concluido`, `falhou`. Nenhum estado interno novo é exposto na API.

## Estados internos propostos

`recebido`, `interpretando`, `validando`, `provisionando`, `aguardando_aprovacao`, `revogando`, `consolidando`, `concluido`, `falhou`.

```mermaid
stateDiagram-v2
 [*] --> recebido
 recebido --> interpretando
 interpretando --> validando
 validando --> aguardando_resposta: dado faltante/inválido
 aguardando_resposta --> validando: resposta consumida
 validando --> provisionando: perfil válido/admissão
 validando --> revogando: perfil válido/desligamento
 provisionando --> aguardando_resposta: sensíveis pendentes
 aguardando_resposta --> provisionando: aprovação/recusa consumida
 provisionando --> consolidando
 revogando --> consolidando
 consolidando --> concluido
 interpretando --> falhou
 validando --> falhou
 provisionando --> falhou: erro não recuperável
 revogando --> falhou: erro não recuperável
```

Pendência: `criada → aguardando → respondida → consumida`. A resposta usa transação/lock `UPDATE ... WHERE status='aguardando'`; zero linhas significa 409. O pedido_id e pendencia_id devem coincidir, impedindo resposta cruzada.

