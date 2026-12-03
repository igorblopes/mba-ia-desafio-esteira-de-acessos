# Máquina de estados

Estados internos: recebido → interpretação → validação → validado → provisionamento ou revogação → concluído; validação pode aguardar informação; provisionamento pode aguardar aprovação; falha é definitiva.

Estados públicos: aguardando_resposta, concluido, falhou. Estados internos intermediários mapeiam para aguardando_resposta.

transicionar rejeita arestas não previstas, exige pedido validado para execução, restringe revogação a desligamento e exige recursos sensíveis para aprovação. Pedido concluído e falho são terminais. A conclusão exige ausência de pendência ativa e de operações obrigatórias pendentes.
