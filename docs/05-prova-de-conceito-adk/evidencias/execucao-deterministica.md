# Evidência sanitizada — execução determinística

Ambiente: Python 3.12.15, `google-adk==2.2.0`, sem credenciais.

Resultados resumidos:

- POC 05: `nivel=pleno`, acessos básicos e pleno.
- POC 06: entradas admissão/desligamento/inválida chegaram às três rotas esperadas.
- POC 07: quatro ramos tiveram intervalos sobrepostos e foram agregados.
- POC 08: join retornou os resultados dos ramos `left` e `right`.
- POC 09: interrupção foi retomada com `approved=true`.
- POC 10: ramo irmão concluiu antes da retomada da aprovação.
- POC 11/12: estado e retomada sobreviveram à troca de serviço/processo.
- POC 16: terceira tentativa concluiu após duas falhas transitórias.

Não há tokens, chaves, dados pessoais ou payloads reais nesta evidência.

