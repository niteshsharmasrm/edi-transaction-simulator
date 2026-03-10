"""Setup configuration for EDI Transaction Simulator."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="edi-transaction-simulator",
    version="1.0.0",
    author="Nitesh Sharma",
    author_email="nitesh@example.com",
    description="A production-grade Python EDI Transaction Simulator for ANSI X12 and UN/EDIFACT documents",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/niteshsharmasrm/edi-transaction-simulator",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Office/Business",
    ],
    python_requires=">=3.8",
    install_requires=[
        "lxml>=4.9.2",
        "pytest>=7.2.0",
        "click>=8.1.3",
    ],
    entry_points={
        "console_scripts": [
            "edi-simulator=src.main:cli",
        ],
    },
)
