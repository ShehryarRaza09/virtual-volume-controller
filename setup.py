"""
Setup script for Virtual Volume Controller
"""
from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_path = Path(__file__).resolve().parent / 'README.md'
with open(readme_path, 'r', encoding='utf-8') as f:
    long_description = f.read()

# Read requirements
requirements_path = Path(__file__).resolve().parent / 'requirements.txt'
with open(requirements_path, 'r') as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name='virtual-volume-controller',
    version='1.0.0',
    author='Your Name',
    author_email='your.email@example.com',
    description='Control system volume using hand gestures through webcam',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/yourusername/virtual-volume-controller',
    packages=find_packages(),
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: End Users/Desktop',
        'Topic :: Multimedia :: Sound/Audio',
        'Topic :: Scientific/Engineering :: Artificial Intelligence',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Operating System :: Microsoft :: Windows',
    ],
    python_requires='>=3.7',
    install_requires=requirements,
    entry_points={
        'console_scripts': [
            'volume-controller=src.main:main',
        ],
    },
)