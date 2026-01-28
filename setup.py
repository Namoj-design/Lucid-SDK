from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="lucid-sdk",
    version="0.1.0",
    author="Namoj Design",
    description="A portable software intelligence and developer feedback engine",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Namoj-design/Lucid-SDK",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Quality Assurance",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "click>=8.1.0",
        "sqlalchemy>=2.0.0",
        "openai>=1.12.0",
        "flask>=3.0.0",
        "flask-cors>=4.0.0",
        "python-dotenv>=1.0.0",
        "pydantic>=2.5.0",
        "rich>=13.7.0",
    ],
    entry_points={
        "console_scripts": [
            "lucid=lucid_cli:cli",
        ],
    },
)
