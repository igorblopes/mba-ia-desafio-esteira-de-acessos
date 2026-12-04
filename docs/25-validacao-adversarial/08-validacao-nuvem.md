# Nuvem

O adaptador classifica 504 como ambíguo. `CloudResilientStrategy` consulta o papel antes da escrita e reconcilia após o resultado ambíguo. No experimento `grava_e_falha`, houve um POST, uma atribuição final e resultado `ja_existente`; nenhum POST adicional foi emitido.
