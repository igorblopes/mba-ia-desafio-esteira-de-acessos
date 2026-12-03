# 10. Mecanismos de falha

Implementação: `Estado.configurar_falha/consumir_falha` (`estado.py:141-159`) e `sistemas.escrever` (`sistemas.py:71-106`). A configuração vale por quantidade de chamadas de escrita do sistema, incluindo DELETE; leituras não consomem falha.

| Sistema/operação | Modo | Resposta | Efeito real | Repetição segura? | Reconciliação |
|---|---|---|---|---|---|
| qualquer escrita | `indisponivel` | 503 | nenhum; `nenhum` | sim, após falha consumir | não para efeito, mas pode aguardar/retry |
| qualquer escrita | `grava_e_falha` | 504 | efeito da função já aplicado | não cega | obrigatória |
| qualquer escrita | `lento` | sucesso normal após 800 ms + `ms` | aplicado | depende da operação | controlar timeout |
| qualquer escrita | `nenhum` | normal | normal | conforme contrato | não |
| consulta | qualquer modo | 200 normal | nenhum | sim | não |

`escrever` chama `aplicar()` antes de alterar 504 e aguardar. Assim, um timeout do cliente ou 504 não significa ausência de efeito. O registro mantém `inicio` e `fim` em ISO UTC; `inicio <= fim`. Para remoções, `grava_e_falha` também pode remover antes de retornar 504.

Falha sem efeito = 503/`nenhum`; falha após efeito = 504 com efeito `criado` ou `removido`; resultado desconhecido = erro/timeout observado pelo cliente antes de conseguir o registro; operação concluída = estado consultável e efeito no registro. O modo `lento` não sinaliza erro, mas expõe risco de timeout externo.

