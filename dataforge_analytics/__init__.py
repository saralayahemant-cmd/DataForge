"""DataForge Analytics Package - Core Analysis Engine"""

__version__ = "1.0.0"
__author__ = "DataForge Team"

from .analyzer import DataQualityAnalyzer
from .profiler import DataProfiler
from .bias_detector import BiasDetector

__all__ = [
    "DataQualityAnalyzer",
    "DataProfiler",
    "BiasDetector",
]
