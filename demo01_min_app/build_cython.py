#python build_cython.py build_ext --inplace
#https://blog.csdn.net/weixin_36078669/article/details/151687672

import sys
from setuptools import setup, Extension
from Cython.Build import cythonize

if sys.version_info[:2] != (3, 12):
    raise SystemExit('Build with CPython 3.12 x64')
mod_list = [Extension(name, [name + '_orig.py'])
            for name in ('render_pipeline', 'push_pull_controller')]
 
setup(
    ext_modules=cythonize(mod_list)
)
