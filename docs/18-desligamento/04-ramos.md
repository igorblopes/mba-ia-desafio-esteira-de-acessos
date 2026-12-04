# Ramos do workflow

`revogar_email`, `revogar_github`, `revogar_chat` e `revogar_nuvem` são
`FunctionNode`s ADK independentes. O `JoinNode` `aguardar_revogacoes` só entrega
os resultados após os quatro ramos, e `consolidar_desligamento` impede conclusão
com falhas, desconhecidos ou residuais.
