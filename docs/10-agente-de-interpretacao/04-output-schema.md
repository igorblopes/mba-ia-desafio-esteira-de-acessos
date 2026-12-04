# Output schema

PedidoInterpretado contém somente tipo, pessoa, time, cargo e nivel. Todos podem ser ausentes; tipo também pode ser null em intenção indeterminada. Configuração extra=forbid rejeita campos não autorizados.

O LlmAgent recebe PedidoInterpretado como output_schema. parse_structured_output exige JSON direto e valida novamente com Pydantic; não extrai JSON de Markdown nem usa regex.
