import inspect
import logging

def get_logger(name: str) -> logging.Logger:
    """ Retorna um logger nomeado de acordo com o módulo"""
    return logging.getLogger(name)

def get_child_classes(module_object: object, initialize: bool = False) -> list:
    """
    Função para retornar classes filhas de um módulo do python

    Args:
        module_object (object): O módulo a ser investigado
        initialize (bool): Se as classes devem ser inicializadas antes de passar para a list
    Returns:
        list: Lista contendo todas as classes filhas do módulo
    """
    try:
        items = []

        for name, obj in inspect.getmembers(module_object, inspect.isclass):
            # Filtra só classes definidas neste pacote (não importadas de outros lugares)
            if obj.__module__.startswith(module_object.__name__):
                # Caso seja habilitado a instanciação das classes filhas
                if initialize:
                    items.append(obj())
                else:
                    items.append(obj)

        return items
    except Exception as e:
        raise e