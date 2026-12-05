import streamlit as st
from abc import ABC,abstractmethod
from typing import Dict, Any
from pandas import DataFrame
from pydantic_settings import SettingsConfigDict
import datetime
from .settings import settings
from .helpers import get_logger
import os

_logger = get_logger(__name__)
class DefaultAttrsMixin:
    """ Mixin padrão para validação de atributos de classes """
    REQUIRED_ATTRS: tuple[str, ...] = ()
    PROTECTED_METHODS: tuple[str, ...] = ()

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        for attr in cls.REQUIRED_ATTRS:
            if attr not in cls.__dict__:
                raise TypeError(
                    f"{cls.__name__} deve definir o atributo '{attr}'"
                )
        for name in cls.PROTECTED_METHODS:
            if name in cls.__dict__:
                raise TypeError(
                    f"{cls.__name__} não pode sobrescrever o método protegido '{name}'"
                )

class ExtraArgsMixin:
    """
    Mixin que fornece uma propriedade 'extra_args' opcional, sobrescrevível. 
    É utilizado para renderização customizada de objetos do streamlit
    """

    @property
    def extra_args(self) -> dict[str, Any]:
        return {}

class BaseSource(DefaultAttrsMixin,ABC):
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
    name: str
    source: BaseSource

    REQUIRED_ATTRS = ("source","name")
    PROTECTED_METHODS = ("load","run")

    @abstractmethod
    def extract(self) -> DataFrame:
        ...
    
    def transform(self, df: DataFrame) -> DataFrame:
        return df

    def load(self, df: DataFrame) -> DataFrame:
        try:
            current_timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            file_path = settings.storage_dir / f"{self.name}_{current_timestamp}.parquet"
            tmp = file_path.with_suffix(".parquet.tmp")
            df.to_parquet(tmp)
            os.replace(tmp, file_path)
            return df
        except Exception as e:
            _logger.exception(f"Erro ao realizar o load de pipeline {self.name}")
            raise
    
    def run(self):
        try:
            raw = self.extract()
            transformed = self.transform(raw)
            return self.load(transformed)
        except Exception as e:
            _logger.exception(f"Erro ao realizar a execução de pipeline {self.name}")
            raise

class BaseMetric(DefaultAttrsMixin, ExtraArgsMixin, ABC):
    """
    Classe base para criação de métricas que serão utilizadas em dashboards
    """

    label: str | None = None
    value: Any = None

    REQUIRED_ATTRS = ("label","value")

    @abstractmethod
    def load(self):
        ...

    def to_metric(self):
        try:
            params = {
                "label": self.label,
                "value": self.value,
                **self.extra_args
            }

            return params
        except Exception as e:
            _logger.exception(f"Erro ao renderizar a métrica {self.label}")
            raise
                  
class BaseView(DefaultAttrsMixin, ExtraArgsMixin, ABC):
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
            _logger.exception(f"Erro ao renderizar a view {self.title}")
            raise
        
