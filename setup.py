from setuptools import setup, find_packages

setup(
    name="dm-app",
    version="1.0.1",
    description="A simple launcher app with GUI.",
    author="HUTHAYFA-A-ALYOSEFY, AMR-M-ALSHAMEERI",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "requests==2.32.4",
        "yt-dlp==2025.8.11",
        "tqdm==4.67.1",
        "Pillow==10.4.0",
        "ffmpeg-python==0.2.0",
    ],
    entry_points={
        'console_scripts': [
            'dm-app=dm_app.gui:main',
        ],
    },
    package_data={
        'dm_app': ['logo.png'],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: OS Independent",
    ],
)