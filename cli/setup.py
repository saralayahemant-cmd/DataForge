"""Setup script for DataForge CLI tool."""

from setuptools import setup, find_packages

setup(
    name="dataforge-cli",
    version="1.0.0",
    description="Enterprise Dataset Quality Analysis Tool - CLI Interface",
    author="DataForge Team",
    license="MIT",
    packages=find_packages(where=".."),
    include_package_data=True,
    install_requires=[
        "click>=8.0.0",
        "rich>=10.0.0",
        "pandas>=1.3.0",
        "requests>=2.26.0",
    ],
    entry_points={
        "console_scripts": [
            "dataforge=cli.dataforge_cli:cli",
        ],
    },
    python_requires=">=3.9",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
