# Integração com resiliência

Todo resultado passa pela estratégia do Passo 13; os nós não implementam retry, backoff, reconciliação ou classificação HTTP. Operações concluídas são recuperáveis pelo `operacao_id` persistido.
