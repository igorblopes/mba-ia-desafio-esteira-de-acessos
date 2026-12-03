# Persistência da auditoria

Eventos são gravados com pedido, sequência, horário e payload completo. A consulta ordena por sequência, horário e ID, garantindo ordenação determinística mesmo com horários iguais.

A tabela possui foreign key para pedido e índice de consulta. Callbacks/plugins ADK não são necessários para a persistência da trilha de negócio nesta etapa; eventos explícitos serão produzidos pelos serviços futuros.
