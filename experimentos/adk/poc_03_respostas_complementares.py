from copy import deepcopy


def merge_missing(original: dict, complement: dict) -> dict:
    result = deepcopy(original)
    for key, value in complement.items():
        if result.get(key) is None and value is not None:
            result[key] = value
    return result


pedido = {"tipo": "admissao", "pessoa": "Rodrigo Salles", "time": None, "cargo": "analista-de-produto", "nivel": "pleno"}
print("invalid", merge_missing(pedido, {"time": "juridico"}))
print("valid", merge_missing(pedido, {"time": "dados"}))
