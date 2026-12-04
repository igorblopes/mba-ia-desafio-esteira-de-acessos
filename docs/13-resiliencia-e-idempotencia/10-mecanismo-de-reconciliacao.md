# Reconciliação

Reconciliação compara estado observado por endpoints normais com o recurso lógico desejado. Ela é separada da decisão e limitada à consulta fornecida pela estratégia. Resultado positivo preserva `identificador_externo`; ausência não autoriza automaticamente novo `POST` após ambiguidade.
