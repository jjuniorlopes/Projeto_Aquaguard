# pages/__init__.py
# Módulo de páginas do AquaGuard

from . import dashboard_page
from . import ml_analysis_page
from . import llm_agent_page
from . import about_page
from . import sanitation_ranking_page
from . import correlation_analysis_page

__all__ = [
    'dashboard_page',
    'ml_analysis_page',
    'llm_agent_page',
    'about_page',
    'sanitation_ranking_page',
    'correlation_analysis_page'
]
