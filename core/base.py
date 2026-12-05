import streamlit as st
from abc import ABC,abstractmethod
from typing import Dict, Any
from pandas import DataFrame
from pydantic_settings import SettingsConfigDict

class DefaultAttrsMixin:
    """ Mixin padrão para validação de atributos de classes """
    REQUIRED_ATTRS: tuple[str, ...] = ()

    @property
    def extra_args(self) -> Dict[str, Any]:
        return {}

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        for attr in cls.REQUIRED_ATTRS:
            if attr not in cls.__dict__:
                raise TypeError(
                    f"{cls.__name__} deve definir o atributo '{attr}'"
                )

class BaseDataSource(DefaultAttrsMixin,ABC):
    """
    Classe base para criação de fontes de dados utilizadas em dashboards
    """
    config: SettingsConfigDict
    REQUIRED_ATTRS = ("config",)

    @abstractmethod
    def connect():
        raise NotImplementedError("É necessário implementar o conector")

class BasePipeline(DefaultAttrsMixin, ABC):
    """
    Classe base para implementação do pipeline de dados a partir de
    fontes de dados
    """

    data_source: BaseDataSource
    REQUIRED_ATTRS = ("data_source",)

    @abstractmethod
    def extract(self) -> DataFrame:
        raise NotImplementedError("É necessário implementar a extração")
    
    @abstractmethod
    def transform(self, df: DataFrame) -> DataFrame:
        return df

    @abstractmethod
    def load(self, df: DataFrame) -> DataFrame:
        return df
    
    def run(self) -> DataFrame:
        raw = self.extract()
        transformed = self.transform(raw)
        return self.load(transformed)

class BaseMetric(DefaultAttrsMixin, ABC):
    """
    Classe base para criação de métricas que serão utilizadas em dashboards
    """

    label: str | None = None
    value: Any = None

    REQUIRED_ATTRS = ("label","value")

    @abstractmethod
    def load(self):
        raise NotImplementedError("É necessário implementar a execução")

    def to_metric(self):
        try:
            params = {
                "label": self.label,
                "value": self.value,
                **self.extra_args
            }

            return params
        except Exception as e:
            raise e
                  
class BaseView(DefaultAttrsMixin, ABC):
    """
    Classe base para padronização de views 
    """

    title: str | None = None
    icon: str | None = None
    url_path: str | None = None
    default: bool = False

    REQUIRED_ATTRS = ("title", "icon", "url_path")

    @abstractmethod
    def page(self):
        """
        Renderização do conteúdo da view
        """
        raise NotImplementedError("É necessário implementar o conteúdo")

    def to_page(self) -> dict:  
        """
        Retorna os parametros necessários para o preenchimento da
        página do streamlit

        Returns:
            dict: Dicionário contendo os dados necessários para o carregamento da página
        """
        try:
            params = {
                "page": self.page,
                "icon": self.icon,
                "title": self.title,
                "default": self.default,
                **self.extra_args
            }
            return params
        except Exception as e:
            raise
        
