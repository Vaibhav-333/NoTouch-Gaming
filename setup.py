"""Minimal setup.py for pip install -e . and PyInstaller compatibility."""

from setuptools import find_packages, setup

setup(
    name="face-controller",
    version="1.0.0",
    description="Gesture-based game controller using MediaPipe Face Mesh",
    packages=find_packages("src"),
    package_dir={"": "src"},
    python_requires=">=3.10",
    install_requires=[
        "opencv-python>=4.8.0",
        "mediapipe>=0.10.0",
        "numpy>=1.24.0",
        "pyautogui>=0.9.54",
        "pyttsx3>=2.90",
        "PyQt6>=6.5.0",
        "PyYAML>=6.0",
    ],
    entry_points={
        "console_scripts": [
            "face-controller=face_controller.__main__:main",
        ],
    },
    include_package_data=True,
    package_data={
        "face_controller": [
            "ui/styles/*.qss",
        ],
    },
)
