from setuptools import find_packages, setup

with open("README.md", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="rinseframe",  # must be unique on PyPI - rename if it is taken
    version="0.1.0",
    description="A small OOP library for cleaning pandas DataFrames.",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="John Lloyd S. Albacite, Danica Violla S. Amper, Hannah Grace Q. Billones, Ran Aikeen H. Chavez, LJ D. Rivas",
    packages=find_packages(exclude=["tests"]),
    install_requires=["pandas>=1.5", "numpy>=1.23"],
    python_requires=">=3.9",
    license="MIT",
)
