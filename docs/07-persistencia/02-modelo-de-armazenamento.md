# Modelo de armazenamento

O schema é inicializado em infrastructure/persistence/database.py com CREATE TABLE IF NOT EXISTS e versão 1.

| Estrutura | Fonte de verdade | Restrição |
|---|---|---|
| pedidos | estado de negócio | pedido_id e versão |
| pedido_sessoes | associação aplicação–ADK | pedido e sessão únicos |
| pendencias | pendência ativa/histórico | uma ativa por pedido |
| respostas_humanas | aceite de resposta | pendencia_id único |
| decisoes | decisão humana | uma decisão por pendência |
| planos | plano calculado | um por pedido |
| operacoes | operação lógica | operação e idempotency key únicos |
| tentativas | chamadas individuais | operação + número únicos |
| resultados_operacoes | efeito conhecido | um consolidado por operação |
| auditoria | trilha de negócio | pedido + sequência únicos |

Payloads são JSON para preservar o modelo tipado; chaves e restrições relacionais protegem invariantes consultadas.
