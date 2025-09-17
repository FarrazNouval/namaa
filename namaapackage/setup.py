from setuptools import setup, find_packages

setup(
    author="Farraz Nouval Hidayatullah",
    description="an end-to-end business administration tools",
    name="namaapackage",
    version="0.1.0",
    packages=find_packages(include=["namaapackage", "namaapackage.*"])
)