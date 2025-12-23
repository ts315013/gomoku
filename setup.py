from setuptools import setup, Extension
import pybind11

ext_modules = [
    Extension(
        "gomoku_ai",
        ["cpp/gomoku_ai.cpp"],
        include_dirs=[pybind11.get_include()],
        language='c++'
    ),
]

setup(
    name="gomoku_ai",
    version="0.0.1",
    author="Gomoku AI Team",
    description="A C++ extension for Gomoku AI",
    ext_modules=ext_modules,
)
