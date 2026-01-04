import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'snack_bot'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Include launch files
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='dave',
    maintainer_email='dave@snackbot.local',
    description='Snack Bot - Mecanum drive robot car for fetching snacks and dog toys',
    license='MIT',
    extras_require={
        'test': ['pytest'],
    },
    entry_points={
        'console_scripts': [
            'motor_test = snack_bot.motor_test:main',
            'motor_driver = snack_bot.motor_driver_node:main',
            'teleop_keyboard = snack_bot.teleop_keyboard:main',
        ],
    },
)
