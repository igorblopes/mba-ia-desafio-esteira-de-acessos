# E-mail

`EmailHttpAdapter` trata HTTP 409 como `JA_EXISTENTE` para o mesmo e-mail e converte falha de transporte em resultado ambíguo. A reconciliação consulta contas. Não foi executado o cenário oficial de admissão pela API nesta etapa; revogação permanece no Passo 26.
