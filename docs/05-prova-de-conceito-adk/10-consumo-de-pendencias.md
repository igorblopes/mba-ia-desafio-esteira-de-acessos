# 10 — Consumo de pendências

O POC demonstrou consumo único por atualização condicional: o primeiro consumidor altera o estado pendente; o segundo recebe conflito equivalente a HTTP 409.

Essa garantia é de aplicação, não uma propriedade automática do ADK. A implementação definitiva deve usar uma transação e uma condição no estado atual, além de registrar consumidor e timestamp.

