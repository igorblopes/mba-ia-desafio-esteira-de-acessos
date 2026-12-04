# Falhas de transporte

Timeouts e erros de transporte são capturados por escrita e representados como ambíguos, sem afirmar ausência de efeito. Falha de leitura ou schema incompatível lança erro de integração; nunca retorna lista vazia fictícia.
